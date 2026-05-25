from django.urls import path
from . import views


urlpatterns = [

    # ==========================================
    # HOME
    # ==========================================

    path(
        '',
        views.home,
        name='home'
    ),

    # ==========================================
    # BOOKING PAGE
    # ==========================================

    path(
        'booking/',
        views.booking_page,
        name='booking'
    ),

    # ==========================================
    # CEK STATUS BOOKING
    # ==========================================
     path(
        'check-slot/',
        views.check_slot,
        name='check_slot'
    ),
    
    path(
        'check-booking/',
        views.check_booking,
        name='check_booking'
    ),

    # ==========================================
    # RIWAYAT BOOKING
    # ==========================================

    path(
        'booking-history/',
        views.booking_history,
        name='booking_history'
    ),

    # ==========================================
    # ADMIN CONFIRM BOOKING
    # ==========================================

    path(
        'confirm-booking/<int:booking_id>/',
        views.confirm_booking,
        name='confirm_booking'
    ),

    # ==========================================
    # ADMIN CANCEL BOOKING
    # ==========================================

    path(
        'cancel-booking/<int:booking_id>/',
        views.cancel_booking,
        name='cancel_booking'
    ),
]