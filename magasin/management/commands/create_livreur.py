from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType
from magasin.models import Commande

class Command(BaseCommand):
    help = 'Crée un utilisateur livreur enregistré avec les permissions nécessaires'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Nom d\'utilisateur du livreur')
        parser.add_argument('email', type=str, help='Email du livreur')
        parser.add_argument('password', type=str, help='Mot de passe du livreur')
        parser.add_argument('first_name', type=str, nargs='?', default='', help='Prénom du livreur')
        parser.add_argument('last_name', type=str, nargs='?', default='', help='Nom du livreur')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']
        first_name = options.get('first_name', '')
        last_name = options.get('last_name', '')

        # Vérifier si l'utilisateur existe déjà
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.ERROR(f'L\'utilisateur {username} existe déjà'))
            return

        # Créer le groupe 'livreur' s'il n'existe pas
        group, created = Group.objects.get_or_create(name='livreur')
        if created:
            self.stdout.write(self.style.SUCCESS('Groupe "livreur" créé'))
            # Ajouter les permissions nécessaires au groupe
            content_type = ContentType.objects.get_for_model(Commande)
            permissions = Permission.objects.filter(
                content_type=content_type,
                codename__in=['change_commande', 'view_commande']
            )
            group.permissions.set(permissions)
            self.stdout.write(self.style.SUCCESS('Permissions ajoutées au groupe'))

        # Créer l'utilisateur
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Ajouter l'utilisateur au groupe 'livreur'
        user.groups.add(group)
        user.save()

        self.stdout.write(self.style.SUCCESS(f'Utilisateur livreur "{username}" créé avec succès'))
        self.stdout.write(f'Email: {email}')
        self.stdout.write(f'Groupe: livreur')
