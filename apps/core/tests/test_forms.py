import pytest

from apps.core.forms import ContactForm


class TestContactForm:
    def test_valid_form(self):
        form = ContactForm(
            data={
                "name": "João Silva",
                "email": "joao@email.com",
                "message": "Mensagem de teste",
            }
        )
        assert form.is_valid()

    def test_empty_name_invalid(self):
        form = ContactForm(
            data={"name": "", "email": "joao@email.com", "message": "Msg"}
        )
        assert not form.is_valid()
        assert "name" in form.errors

    def test_empty_email_invalid(self):
        form = ContactForm(data={"name": "João", "email": "", "message": "Msg"})
        assert not form.is_valid()
        assert "email" in form.errors

    def test_invalid_email_format(self):
        form = ContactForm(
            data={"name": "João", "email": "email-invalido", "message": "Msg"}
        )
        assert not form.is_valid()
        assert "email" in form.errors

    def test_empty_message_invalid(self):
        form = ContactForm(
            data={"name": "João", "email": "joao@email.com", "message": ""}
        )
        assert not form.is_valid()
        assert "message" in form.errors

    def test_all_fields_empty(self):
        form = ContactForm(data={})
        assert not form.is_valid()
        assert len(form.errors) == 3

    def test_filled_honeypot_is_spam(self):
        form = ContactForm(
            data={
                "name": "Bot",
                "email": "bot@email.com",
                "message": "Promo",
                "website": "https://spam.example",
            }
        )
        assert form.is_valid()
        assert form.is_spam()

    def test_empty_honeypot_is_not_spam(self):
        form = ContactForm(
            data={"name": "João", "email": "joao@email.com", "message": "Msg"}
        )
        assert form.is_valid()
        assert not form.is_spam()

    def test_widgets_have_placeholders(self):
        form = ContactForm()
        name_attrs = form.fields["name"].widget.attrs
        email_attrs = form.fields["email"].widget.attrs
        assert name_attrs["placeholder"] == "Como posso chamar você?"
        assert email_attrs["placeholder"] == "voce@empresa.com"
        assert "placeholder" in form.fields["message"].widget.attrs
        assert name_attrs["autocomplete"] == "name"
        assert email_attrs["autocomplete"] == "email"

    def test_errors_mark_fields_for_assistive_tech(self):
        form = ContactForm(data={"name": "João", "email": "x", "message": ""})
        assert not form.is_valid()
        assert form.fields["email"].widget.attrs["aria-invalid"] == "true"
        assert form.fields["email"].widget.attrs["aria-describedby"] == "email-error"
        assert "aria-invalid" not in form.fields["name"].widget.attrs

    def test_error_marks_do_not_leak_between_instances(self):
        ContactForm(data={}).is_valid()
        assert "aria-invalid" not in ContactForm().fields["name"].widget.attrs
