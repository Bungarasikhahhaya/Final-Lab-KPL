from django.urls import path

from . import views


urlpatterns = [

    # ==========================================
    # HOME / LANDING PAGE / DASHBOARD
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
    # DETAIL BOOKING
    # ==========================================

    path(
        'booking-detail/<int:booking_id>/',
        views.booking_detail,
        name='booking_detail'
    ),

    # ==========================================
    # AJAX CHECK SLOT
    # ==========================================

    path(
        'check-slot/',
        views.check_slot,
        name='check_slot'
    ),

    # ==========================================
    # CEK STATUS BOOKING
    # ==========================================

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

    path(
        'get-booked-times/',
        views.get_booked_times,
        name='get_booked_times'
    ),

    path(
    'admin-dashboard/',
    views.admin_dashboard,
    name='admin_dashboard'
    ),

    path(
        'admin-booking-confirm/<int:booking_id>/',
        views.admin_booking_confirm,
        name='admin_booking_confirm'
    ),

    path(
        'admin-booking-cancel/<int:booking_id>/',
        views.admin_booking_cancel,
        name='admin_booking_cancel'
    ),
    
    path(
    'api/bookings/',
    views.api_get_bookings
    ),

    path(
        'api/bookings/create/',
        views.api_create_booking
    ),

    path(
        'api/bookings/<int:booking_id>/',
        views.api_get_booking
    ),

    path(
        'api/bookings/<int:booking_id>/update/',
        views.api_update_booking
    ),

    path(
        'api/bookings/<int:booking_id>/delete/',
        views.api_delete_booking
    ),
]