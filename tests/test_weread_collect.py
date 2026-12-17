"""微信读书补充采集器的纯函数测试（无需网络、无需 Cookie）。"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from weread_collect import (  # noqa: E402
    AuthError,
    CollectError,
    api_payload,
    biz_to_book_id,
    check_api_error,
    extract_div,
    extract_published_from_html,
    find_review,
    html_to_markdown,
    normalize_ts,
    review_id_to_mp_url,
)


class BookIdTests(unittest.TestCase):
    def test_biz_to_book_id(self) -> None:
        self.assertEqual(biz_to_book_id("MzAwNjQwNzU2NQ=="), "MP_WXS_3006407565")
        self.assertEqual(biz_to_book_id("Mzg3NjgyODE2MQ=="), "MP_WXS_3876828161")

    def test_biz_invalid(self) -> None:
        with self.assertRaises(CollectError):
            biz_to_book_id("")
        with self.assertRaises(CollectError):
            biz_to_book_id("not-base64!!!")


class UrlRestoreTests(unittest.TestCase):
    def test_review_id_with_book_prefix(self) -> None:
        self.assertEqual(
            review_id_to_mp_url("MP_WXS_3006407565", "MP_WXS_3006407565_abcDEF123456"),
            "https://mp.weixin.qq.com/s/abcDEF123456",
        )

    def test_tilde_restored_to_underscore(self) -> None:
        self.assertEqual(
            review_id_to_mp_url("MP_WXS_3006407565", "MP_WXS_3006407565_abc~DEF123456"),
            "https://mp.weixin.qq.com/s/abc_DEF123456",
        )

    def test_fallback_to_original_id(self) -> None:
        self.assertEqual(
            review_id_to_mp_url("MP_WXS_3006407565", "OTHER_x", "other~Token_1"),
            "https://mp.weixin.qq.com/s/other_Token_1",
        )

    def test_invalid_token_rejected(self) -> None:
        with self.assertRaises(CollectError):
            review_id_to_mp_url("MP_WXS_3006407565", "MP_WXS_3006407565_bad/token")


class ApiPayloadTests(unittest.TestCase):
    def test_non_json_returns_empty(self) -> None:
        self.assertEqual(api_payload("<html>not json</html>"), {})

    def test_auth_codes_raise(self) -> None:
        for code in (-2010, -2012, -2041, -2042, -2014):
            with self.subTest(code=code), self.assertRaises(AuthError):
                check_api_error({"errCode": code})
        with self.assertRaises(AuthError):
            check_api_error({"errcode": "-2012"})

    def test_ok_codes_pass(self) -> None:
        check_api_error({"errCode": 0})
        check_api_error({})
        check_api_error({"errCode": "0"})

    def test_other_error_raises_collect_error(self) -> None:
        with self.assertRaises(CollectError):
            check_api_error({"errCode": -9999})

    def test_find_review_recurses(self) -> None:
        data = {"reviews": [{"subReviews": [{"review": {"reviewId": "MP_WXS_1_t", "title": "T"}}]}]}
        review = find_review(data)
        self.assertEqual(review["reviewId"], "MP_WXS_1_t")
        self.assertEqual(review["title"], "T")
        self.assertEqual(find_review({"foo": 1}), {})


class TimestampTests(unittest.TestCase):
    def test_seconds_and_millis(self) -> None:
        self.assertEqual(normalize_ts(1732079400000), normalize_ts(1732079400))
        self.assertTrue(normalize_ts(1732079400).startswith("2024-11-"))
        self.assertIn("+08:00", normalize_ts(1732079400))

    def test_invalid(self) -> None:
        self.assertEqual(normalize_ts("bad"), "")
        self.assertEqual(normalize_ts(None), "")
        self.assertEqual(normalize_ts(123), "")

    def test_extract_published_from_html(self) -> None:
        self.assertEqual(
            extract_published_from_html("<script>var ct = '1797388200';</script>"),
            normalize_ts(1797388200),
        )
        self.assertEqual(extract_published_from_html("<html>无时间字段</html>"), "")


class HtmlTests(unittest.TestCase):
    def test_extract_div_nested(self) -> None:
        html = '<div id="js_content"><div><p>正文</p></div></div><div>尾部</div>'
        frag = extract_div(html, "js_content")
        self.assertIn("正文", frag)
        self.assertNotIn("尾部", frag)

    def test_markdown_from_html(self) -> None:
        html = '<div id="js_content"><h2>标题</h2><p>第一段正文内容</p><p>第二段正文内容</p></div>'
        md = html_to_markdown(html)
        self.assertIn("## 标题", md)
        self.assertIn("第一段正文内容", md)
        self.assertIn("第二段正文内容", md)

    def test_markdown_from_json_wrapped(self) -> None:
        html = '<div id="js_content"><p>JSON 包裹的正文内容</p></div>'
        wrapped = json.dumps({"data": {"content": html}})
        self.assertIn("JSON 包裹的正文内容", html_to_markdown(wrapped))

    def test_no_content_returns_empty(self) -> None:
        self.assertEqual(html_to_markdown("<html><body>无正文容器</body></html>"), "")


if __name__ == "__main__":
    unittest.main()
