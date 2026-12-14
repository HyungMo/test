"""keep.md 「요청」 6줄(12)과 「문의」(48~51)."""
import json
import re

from tests.support import LegacyCase, View, _walk as walk, between, text_of

OK = {"subject": "Hello", "your_name": "Tester", "your_email": "tester@example.com",
      "purpose": "Question", "body": "Where is the nearest bakery?"}
REQUIRED = "This field is required"


def thanks(view):
    m = re.search(r"Thanks![^.]*\.", view.text())
    return m.group(0) if m else None


class ContactTests(LegacyCase):
    area = "contact"

    def send(self, data):
        resp = self.client.post("/contact-us/", data)
        return resp, View(resp)

    def test_l012_send_from_menu_shows_thanks(self):
        """요청 12줄: 메뉴의 Contact Us로 들어가 문의를 보내면 감사 화면이 뜬다."""
        href = self.view("/").first_link("Contact Us")[1]
        opened = self.view(href)
        resp, page = self.send(OK)
        self.check("L12", {"opened": opened.status, "thanks": thanks(page), "status": resp.status_code})

    def test_l048_form_fields(self):
        """48줄: /contact-us/ 의 Subject, Your Name, Your Email, Purpose(Comment/Question/Feedback), Body 폼."""
        page = self.view("/contact-us/")
        form = None
        for f in page.all("form"):
            if any(n.attrs.get("name") == "subject" for n in walk(f)):
                form = f
        fields, options, labels = [], [], []
        for n in walk(form):
            if n.tag == "label":
                labels.append(text_of(n))
            elif n.tag in ("input", "select", "textarea"):
                kind = n.attrs.get("type", n.tag)
                if kind in ("hidden",):
                    continue
                fields.append({"name": n.attrs.get("name"), "tag": n.tag, "type": kind})
                if n.tag == "select":
                    options = [text_of(o) for o in walk(n) if o.tag == "option"]
        self.check("L48", {"status": page.status, "labels": labels, "fields": fields, "purpose_options": options})

    def test_l049_required_BUG_only_subject_error_shown(self):
        """49줄: 필수 칸을 비우고 보낸다. BUG: 오류 문구는 제목(Subject) 칸 때문일 때만 나오고,
        이름·이메일·내용 칸을 비웠을 때나 이메일 형식이 틀렸을 때는 아무 문구 없이 같은 폼이 다시 나온다
        (원본 동작을 지킨다)."""
        cases = {
            "all_blank": {k: "" for k in OK},
            "subject_blank": dict(OK, subject=""),
            "name_blank": dict(OK, your_name=""),
            "email_blank": dict(OK, your_email=""),
            "body_blank": dict(OK, body=""),
            "email_invalid": dict(OK, your_email="not-an-email"),
        }
        out = {}
        for name, data in cases.items():
            resp, page = self.send(data)
            text = page.text()
            out[name] = {
                "status": resp.status_code,
                "required_notices": text.count(REQUIRED),
                "invalid_email_notice": text.count("Enter a valid email address"),
                "thanks": thanks(page),
            }
        self.check("L49", out)

    def test_l050_thanks_BUG_no_redirect(self):
        """50줄: 모두 채워 보내면 감사 화면이 뜬다. BUG: 다른 주소로 이동하지 않고 그 자리(POST 응답)에서
        감사 화면이 나와, 새로고침하면 같은 문의가 다시 전송된다(원본 동작을 지킨다)."""
        resp, page = self.send(OK)
        self.check("L50", {
            "status": resp.status_code,
            "redirect_to": resp.get("Location"),
            "thanks": thanks(page),
            "headings": page.headings()[:2],
        })

    def test_l051_submission_saved(self):
        """51줄: 보낸 문의가 DB에 남는다(전송 전후 개수와 저장된 값)."""
        from wagtail.contrib.forms.models import FormSubmission

        before = FormSubmission.objects.count()
        self.send(OK)
        after = FormSubmission.objects.count()
        newest = FormSubmission.objects.order_by("-id").first()
        # 저장된 값: 옛 판은 JSON 문자열, 새 판은 딕셔너리로 돌려준다(값은 같다)
        stored = newest.form_data if isinstance(newest.form_data, dict) else json.loads(newest.form_data)
        self.check("L51", {"before": before, "after": after, "stored": stored})
