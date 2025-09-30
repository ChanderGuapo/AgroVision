from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

STATES = (
    ('', '---------'),
    ('managua', 'Managua'),
    ('masaya', 'Masaya'),
)

MUNICIPALITIES = {
    'managua': (
        ('managua', 'Managua'),
        ('ciudad_sandino', 'Ciudad Sandino'),
        ('el_crucero', 'El Crucero'),
        ('mateare', 'Mateare')),

    'masaya': (
        ('masaya', 'Masaya'),
        ('catarina', 'Catarina'),
        ('la_concepcion', 'La Concepción'),
        ('masatepe', 'Masatepe')),
}


# --- FORMULARIO DE REGISTRO (Corregido) ---
class UserRegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Nombre", max_length=150)
    email = forms.EmailField(label="Email")

    state = forms.ChoiceField(
        label="Departamento",
        choices=STATES,
        widget=forms.Select(attrs={
            'hx-get': '/load-municipalities/',
            # APUNTAMOS A UN DIV CONTENEDOR
            'hx-target': '#municipality-select-wrapper',
            # REEMPLAZAMOS EL CONTENEDOR ENTERO
            'hx-swap': 'outerHTML',
            'hx-trigger': 'change',
        })
    )

    municipality = forms.ChoiceField(
        label="Municipio",
        choices=(('', 'Primero selecciona un departamento'),)
    )
    role = forms.ChoiceField(label="Cargo o Rol", choices=Profile.ROLE_CHOICES)

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('first_name', 'email',)

    # UN ÚNICO Y CORRECTO MÉTODO __init__
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Lógica para la carga dinámica de municipios
        if 'state' in self.data:
            try:
                state_id = self.data.get('state')
                self.fields['municipality'].choices = MUNICIPALITIES.get(state_id, [])
            except (ValueError, TypeError, KeyError):
                pass

    # UN ÚNICO Y CORRECTO MÉTODO save
    def save(self, commit=True):
        user = super().save(commit=True)
        # Creamos el perfil asociado
        Profile.objects.create(
            user=user,
            state=self.cleaned_data.get('state'),
            municipality=self.cleaned_data.get('municipality'),
            role=self.cleaned_data.get('role')
        )
        return user


class Meta(UserCreationForm.Meta):
    model = User
    fields = ('username', 'first_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.email = self.cleaned_data['email']

        if commit:
            user.save()
            Profile.objects.create(
                user=user,
                state=self.cleaned_data['state'],
                municipality=self.cleaned_data['municipality']
            )
        return user

class UserUpdateForm(forms.ModelForm):
        # Hereda de ModelForm y se vincula al modelo User
        class Meta:
            model = User
            fields = ['first_name', 'email']  # Campos que el usuario puede editar
            labels = {
                'first_name': 'Nombre Completo',
                'email': 'Correo Electrónico'
            }


class ProfileUpdateForm(forms.ModelForm):
    # Hereda de ModelForm y se vincula al modelo Profile

    # ¡AÑADIMOS EL WIDGET CON ATRIBUTOS HTMX AQUÍ!
    state = forms.ChoiceField(
        choices=STATES,
        label="Departamento",
        widget=forms.Select(attrs={
            'hx-get': '/load-municipalities/',  # Apunta a la misma URL que ya funciona
            'hx-target': '#id_municipality',  # Apunta al campo de municipio de este formulario
            'hx-trigger': 'change'
        })
    )

    municipality = forms.ChoiceField(choices=[], label="Municipio")

    class Meta:
        model = Profile
        fields = ['state', 'municipality']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Lógica para poblar los municipios cuando se envía el formulario (POST)
        if 'state' in self.data:
            try:
                state_id = self.data.get('state')
                self.fields['municipality'].choices = MUNICIPALITIES.get(state_id, [])
            except (ValueError, TypeError, KeyError):
                pass
        # Lógica para poblar los municipios cuando se carga la página por primera vez (GET)
        elif self.instance and self.instance.state:
            self.fields['municipality'].choices = MUNICIPALITIES.get(self.instance.state, [])