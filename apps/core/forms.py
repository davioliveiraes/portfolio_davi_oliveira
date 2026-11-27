from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Contact


class ContactForm(forms.ModelForm):
    # Honeypot: escondido de quem usa o site, mas bots preenchem todo campo
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
    )

    class Meta:
        model = Contact
        fields = ("name", "email", "message")
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": _("Como posso chamar você?"),
                    "autocomplete": "name",
                }
            ),
            "email": forms.EmailInput(
                attrs={"placeholder": _("voce@empresa.com"), "autocomplete": "email"}
            ),
            "message": forms.Textarea(
                attrs={
                    "placeholder": _("Me conte sobre seu projeto ou oportunidade…"),
                    "rows": 5,
                }
            ),
        }

    def full_clean(self):
        super().full_clean()
        # Campo com erro fica marcado e ligado à mensagem para leitores de tela
        for name in self.errors:
            if name in self.fields:
                self.fields[name].widget.attrs.update(
                    {"aria-invalid": "true", "aria-describedby": f"{name}-error"}
                )

    def is_spam(self):
        return bool(self.cleaned_data.get("website"))
