from django import forms

class SigninForm(forms.Form):
    email = forms.EmailField(label='Email')
    password = forms.CharField(label='Password', widget=forms.PasswordInput(render_value=True))
    save = forms.BooleanField(label='save on this computer',required=False)