from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from django.contrib import messages
from annonces.models import Annonce
from .models import Paiement, ContactDebloque


@login_required
def paiement_view(request, annonce_id):
    """Vue pour le paiement d'un contact"""
    annonce = get_object_or_404(Annonce, pk=annonce_id, statut='active')
    
    # Vérifier si le contact est déjà débloqué
    if ContactDebloque.acces_valide(request.user, annonce_id).exists():
        messages.info(request, 'Vous avez déjà débloqué ce contact.')
        return redirect('annonces:annonce_detail', pk=annonce_id)
    
    if request.method == 'POST':
        methode = request.POST.get('paymentMethod')
        numero_telephone = request.POST.get('phonePayment')
        montant = 1000  # Montant fixe pour débloquer un contact
        
        with transaction.atomic():
            # Sérialiser les doubles soumissions pour cette annonce.
            Annonce.objects.select_for_update().get(pk=annonce_id)
            if ContactDebloque.acces_valide(request.user, annonce_id).exists():
                return redirect('annonces:annonce_detail', pk=annonce_id)
            paiement = Paiement.objects.create(
                user=request.user, annonce=annonce, montant=montant,
                methode=methode, numero_telephone=numero_telephone, statut='valide',
            )
            ContactDebloque.objects.update_or_create(
                user=request.user, annonce=annonce,
                defaults={
                    'paiement': paiement,
                    'est_actif': True,
                    'date_expiration': timezone.now() + timedelta(days=3),
                },
            )

        messages.success(request, 'Contact débloqué avec succès!')
        return redirect('annonces:annonce_detail', pk=annonce_id)
    
    return render(request, 'paiements/paiement.html', {
        'annonce': annonce
    })
