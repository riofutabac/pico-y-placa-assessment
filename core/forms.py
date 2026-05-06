import re

from django import forms

from core.services import normalize_plate

PLATE_PATTERN = re.compile(r"^[A-Z]{2,3}\d{3,4}$")

TIME_CHOICES = [(f"{h:02d}:{m:02d}", f"{h:02d}:{m:02d}") for h in range(24) for m in (0, 15, 30, 45)]



class CirculationForm(forms.Form):
    plate = forms.CharField(
        max_length=15,
        label="Número de placa",
        widget=forms.TextInput(attrs={
            "placeholder": "Ej: PBA-1234",
            "class": "field__input",
            "autocomplete": "off",
        }),
    )
    date = forms.DateField(
        label="Fecha",
        widget=forms.DateInput(attrs={"type": "date", "class": "field__input"}),
    )
    time = forms.TimeField(
        label="Hora",
        widget=forms.Select(choices=TIME_CHOICES, attrs={"class": "field__input"}),
    )

    def clean_plate(self):
        plate = self.cleaned_data["plate"]
        if not PLATE_PATTERN.match(normalize_plate(plate)):
            raise forms.ValidationError(
                "Formato de placa inválido. Ejemplo válido: PBA-1234 o ABC123."
            )
        return plate
