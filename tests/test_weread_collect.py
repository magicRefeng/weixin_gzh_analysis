"""微信读书补充采集器的纯函数测试（无需网络、无需 Cookie）。"""

from __future__ import annotations

import json
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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
    format_cookie_header,
    html_to_markdown,
    merge_set_cookie,
    normalize_ts,
    parse_cookie_header,
    persist_cookie_file,
    renew_cookie,
    review_id_to_mp_url,
)


class BookIdTests(unittest.TestCase):
    def test_biz_to_book_id(self) -> None:
        self.assertEqual(biz_to_book_id("MzAwNjQwNzU2NQ=="), "MP_WXS_3006407565")
        self.assertEqual(biz_to_book_id("Mzg3NjgyODE2MQ=="), "MP_WXS_3876828161")
        self.assertEqual(biz_to_book_id("MzIzODIzNzE0NQ=="), "MP_WXS_3238237145")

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


class CookieRenewalTests(unittest.TestCase):
    def test_parse_preserves_equals_and_order(self) -> None:
        cookie = "wr_vid=123; wr_rt=web%40x%3D; wr_skey=abc"
        parsed = parse_cookie_header(cookie)
        self.assertEqual(list(parsed), ["wr_vid", "wr_rt", "wr_skey"])
        self.assertEqual(parsed["wr_rt"], "web%40x%3D")
        self.assertEqual(format_cookie_header(parsed), cookie)

    def test_merge_updates_skey_and_preserves_long_lived_fields(self) -> None:
        merged, updated = merge_set_cookie(
            "wr_vid=123; wr_skey=old; wr_rt=long; custom=keep",
            ["wr_skey=new; Path=/; HttpOnly", "wr_vid=123; Path=/"],
        )
        self.assertEqual(updated, ["wr_skey"])
        self.assertEqual(parse_cookie_header(merged), {
            "wr_vid": "123", "wr_skey": "new", "wr_rt": "long", "custom": "keep",
        })

    def test_merge_ignores_deleted_and_empty_values(self) -> None:
        merged, updated = merge_set_cookie(
            "wr_vid=123; wr_skey=old",
            ["wr_skey=; Max-Age=0; Path=/", "wr_rt=; Path=/"],
        )
        self.assertEqual(updated, [])
        self.assertEqual(parse_cookie_header(merged)["wr_skey"], "old")

    @staticmethod
    def _response(body: str, set_cookie: list[str] | None = None) -> Any:
        class Headers:
            def get_all(self, name: str, default: Any = None) -> Any:
                return set_cookie or [] if name.lower() == "set-cookie" else default

            def get(self, name: str, default: Any = None) -> Any:
                return default

        class Response:
            headers = Headers()

            def __enter__(self) -> "Response":
                return self

            def __exit__(self, *args: Any) -> None:
                return None

            def read(self) -> bytes:
                return body.encode("utf-8")

        return Response()

    def test_renewal_success_uses_new_skey(self) -> None:
        response = self._response('{"succ":1}', ["wr_skey=new; Path=/; HttpOnly"])
        with patch("weread_collect.urllib.request.urlopen", return_value=response) as opened:
            refreshed, meta = renew_cookie("wr_vid=123; wr_skey=old; wr_rt=long")
        request = opened.call_args.args[0]
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(json.loads(request.data), {"rq": "%2Fweb%2Fbook%2Fread", "ql": False})
        self.assertEqual(request.get_header("Cookie"), "wr_vid=123; wr_skey=old; wr_rt=long")
        self.assertEqual(parse_cookie_header(refreshed)["wr_skey"], "new")
        self.assertEqual(parse_cookie_header(refreshed)["wr_rt"], "long")
        self.assertTrue(meta["renewed"])
        self.assertTrue(meta["wr_skey_changed"])
        self.assertEqual(meta["updated_cookies"], ["wr_skey"])

    def test_renewal_accepts_minus_12013_with_new_skey(self) -> None:
        response = self._response(
            '{"errCode":-12013}',
            ["wr_skey=new; Path=/", "wr_rt=long2; Path=/"],
        )
        with patch("weread_collect.urllib.request.urlopen", return_value=response):
            refreshed, meta = renew_cookie("wr_vid=123; wr_skey=old; wr_rt=long")
        parsed = parse_cookie_header(refreshed)
        self.assertEqual(parsed["wr_skey"], "new")
        self.assertEqual(parsed["wr_rt"], "long2")
        self.assertEqual(meta["renewal_code"], -12013)
        self.assertTrue(meta["renewed"])

    def test_renewal_requires_success_and_new_skey(self) -> None:
        cases = [
            ('{"succ":0}', ["wr_skey=new; Path=/"]),
            ('{"succ":1}', []),
            ('{"succ":1}', ["wr_rt=new; Path=/"]),
        ]
        for body, cookies in cases:
            with self.subTest(body=body, cookies=cookies):
                with patch("weread_collect.urllib.request.urlopen",
                           return_value=self._response(body, cookies)):
                    with self.assertRaises(AuthError):
                        renew_cookie("wr_vid=123; wr_skey=old; wr_rt=long")

    def test_renewal_rejects_identity_change(self) -> None:
        response = self._response('{"succ":1}', [
            "wr_skey=new; Path=/", "wr_vid=999; Path=/",
        ])
        with patch("weread_collect.urllib.request.urlopen", return_value=response):
            with self.assertRaises(AuthError):
                renew_cookie("wr_vid=123; wr_skey=old; wr_rt=long")

    def test_persist_cookie_file_is_atomic_and_private(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private" / "weread_cookie"
            persist_cookie_file(path, "wr_vid=123; wr_skey=new; wr_rt=long")
            self.assertEqual(path.read_text(encoding="utf-8").strip(),
                             "wr_vid=123; wr_skey=new; wr_rt=long")
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(path.parent.stat().st_mode), 0o700)
            self.assertEqual(list(path.parent.iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
