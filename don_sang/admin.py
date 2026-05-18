from django.contrib import admin
from django.utils.html import format_html
from .models import Donneur, Hopital, DemandeUrgente, Don, Campagne, Inscription, ReponseAppel


@admin.register(Donneur)
class DonneurAdmin(admin.ModelAdmin):
    list_display  = ('user','groupe_sanguin','sexe','ville','actif','eligibilite')
    list_filter   = ('groupe_sanguin','sexe','actif','ville')
    search_fields = ('user__username','user__first_name','user__last_name','ville')
    list_editable = ('actif',)

    def eligibilite(self, obj):
        if obj.est_eligible():
            return format_html('<span style="color:green;font-weight:bold;">✅ Éligible</span>')
        return format_html('<span style="color:red;">❌ Non éligible ({})</span>', obj.prochaine_date_eligibilite())
    eligibilite.short_description = 'Éligibilité'


@admin.register(Hopital)
class HopitalAdmin(admin.ModelAdmin):
    list_display  = ('nom','ville','agrement','valide','date_inscription')
    list_filter   = ('valide','ville')
    search_fields = ('nom','ville','agrement')
    list_editable = ('valide',)
    actions       = ['valider','invalider']

    def valider(self, request, queryset):
        queryset.update(valide=True)
        self.message_user(request, f"{queryset.count()} hôpital(aux) validé(s).")
    valider.short_description = "✅ Valider les hôpitaux sélectionnés"

    def invalider(self, request, queryset):
        queryset.update(valide=False)
        self.message_user(request, f"{queryset.count()} hôpital(aux) invalidé(s).")
    invalider.short_description = "❌ Invalider les hôpitaux sélectionnés"


@admin.register(DemandeUrgente)
class DemandeUrgenteAdmin(admin.ModelAdmin):
    list_display  = ('hopital','groupe_sanguin','quantite','delai','statut','nb_reponses','date_publication')
    list_filter   = ('groupe_sanguin','statut','hopital__ville')
    search_fields = ('hopital__nom',)
    list_editable = ('statut',)

    def nb_reponses(self, obj):
        return obj.nb_reponses()
    nb_reponses.short_description = 'Réponses'


@admin.register(Don)
class DonAdmin(admin.ModelAdmin):
    list_display  = ('donneur','hopital','date_don','valide','confirme_hopital')
    list_filter   = ('valide','confirme_hopital','date_don')
    search_fields = ('donneur__username','hopital__nom')
    list_editable = ('confirme_hopital',)
    date_hierarchy = 'date_don'


@admin.register(Campagne)
class CampagneAdmin(admin.ModelAdmin):
    list_display  = ('nom','hopital','date','lieu','capacite_totale','places_restantes_display')
    list_filter   = ('date','hopital')
    search_fields = ('nom','lieu')

    def places_restantes_display(self, obj):
        return obj.places_restantes()
    places_restantes_display.short_description = 'Places restantes'


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display  = ('donneur','campagne','creneau_horaire','present','date_inscription')
    list_filter   = ('present','campagne')
    list_editable = ('present',)


@admin.register(ReponseAppel)
class ReponseAppelAdmin(admin.ModelAdmin):
    list_display  = ('donneur','demande','statut','date_reponse')
    list_filter   = ('statut',)
    list_editable = ('statut',)
