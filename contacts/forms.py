from django import forms
from .models import Contact

class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'phone', 'email'] 

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # 1. First check: Did they type any letters or symbols?
        if not phone.isdigit():
            raise forms.ValidationError("Phone numbers can only contain numbers (no letters or spaces).") 
        # 2. Second check: Is it exactly 10 digits long?
        if len(phone) != 10:
            raise forms.ValidationError("Please enter exactly 10 digits.")
            
        return phone