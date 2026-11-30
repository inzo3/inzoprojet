from datetime import timedelta

from django.contrib import admin
from django.db.models import Sum
from django.utils import timezone
from .models import Paiement, ContactDebloque


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ['user', 'annonce', 'montant', 'methode', 'statut', 'date_paiement']
    list_filter = ['statut', 'methode', 'date_paiement']
    search_fields = ['user__username', 'user__email', 'transaction_id']

    def changelist_view(self, request, extra_context=None):
        context = dict(extra_context or {})
        if request.user.is_superuser:
            context['revenus_30j'] = self.get_queryset(request).filter(
                statut='valide',
                date_paiement__gte=timezone.now() - timedelta(days=30),
            ).aggregate(total=Sum('montant', default=0))['total']
        return super().changelist_view(request, extra_context=context)


@admin.register(ContactDebloque)
class ContactDebloqueAdmin(admin.ModelAdmin):
    list_display = ['user', 'annonce', 'date_deblocage', 'date_expiration', 'est_actif']
    list_filter = ['est_actif', 'date_deblocage']
