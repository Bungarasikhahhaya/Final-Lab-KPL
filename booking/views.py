from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib import messages

from .models import Field, Booking

from django.http import JsonResponse


# ==========================================
# HOME PAGE
# ==========================================

def home(request):

    category = request.GET.get('category')

    # FILTER BERDASARKAN KATEGORI
    if category:

        fields = Field.objects.filter(
            category=category
        )

    else:

        fields = Field.objects.all()

    # BOOKING YANG SUDAH CONFIRMED
    bookings = Booking.objects.filter(
        status='Confirmed'
    ).order_by(
        'booking_date',
        'booking_time'
    )

    return render(request, 'home.html', {
        'fields': fields,
        'bookings': bookings,
        'selected_category': category
    })


# ==========================================
# BOOKING PAGE
# ==========================================

def booking_page(request):

    fields = Field.objects.all()

    if request.method == 'POST':

        customer_name = request.POST.get(
            'customer_name'
        )

        phone = request.POST.get(
            'phone'
        )

        booking_date = request.POST.get(
            'booking_date'
        )

        booking_time = request.POST.get(
            'booking_time'
        )

        field_id = request.POST.get(
            'field_id'
        )

        note = request.POST.get(
            'note'
        )

        payment_method = request.POST.get(
            'payment_method'
        )

        payment_proof = request.FILES.get(
            'payment_proof'
        )

        # VALIDASI LAPANGAN
        if not field_id:

            messages.error(
                request,
                'Silakan pilih lapangan.'
            )

            return redirect('/booking/')

        field = get_object_or_404(
            Field,
            id=field_id
        )

        # VALIDASI PEMBAYARAN
        if not payment_method:

            messages.error(
                request,
                'Silakan pilih metode pembayaran.'
            )

            return redirect('/booking/')

        # VALIDASI BUKTI PEMBAYARAN
        if not payment_proof:

            messages.error(
                request,
                'Silakan upload bukti pembayaran.'
            )

            return redirect('/booking/')

        # ==========================================
        # CEK JADWAL YANG SUDAH CONFIRMED
        # ==========================================

        booking_exists = Booking.objects.filter(
            field=field,
            booking_date=booking_date,
            booking_time=booking_time,
            status='Confirmed'
        ).exists()

        if booking_exists:

            messages.error(
                request,
                'Jadwal sudah penuh karena telah dikonfirmasi admin.'
            )

            return redirect('/booking/')

        # ==========================================
        # SIMPAN BOOKING
        # ==========================================

        Booking.objects.create(
            customer_name=customer_name,
            phone=phone,
            booking_date=booking_date,
            booking_time=booking_time,
            field=field,
            note=note,
            payment_method=payment_method,
            payment_proof=payment_proof,
            status='Pending'
        )

        messages.success(
            request,
            'Booking berhasil dibuat dan menunggu konfirmasi admin!'
        )

        return redirect('/booking/')

    return render(request, 'booking.html', {
        'fields': fields
    })


# ==========================================
# CEK STATUS BOOKING
# ==========================================

def check_booking(request):

    bookings = []

    phone = request.GET.get('phone')

    if phone:

        bookings = Booking.objects.filter(
            phone=phone
        ).order_by(
            '-created_at'
        )

    return render(request, 'check_booking.html', {
        'bookings': bookings
    })


# ==========================================
# RIWAYAT BOOKING
# ==========================================

def booking_history(request):

    bookings = []

    phone = request.GET.get('phone')

    if phone:

        bookings = Booking.objects.filter(
            phone=phone
        ).order_by(
            '-created_at'
        )

    return render(request, 'booking_history.html', {
        'bookings': bookings
    })


# ==========================================
# ADMIN CONFIRM BOOKING
# ==========================================

def confirm_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    # CONFIRM BOOKING
    booking.status = 'Confirmed'

    booking.save()

    messages.success(
        request,
        'Booking berhasil dikonfirmasi.'
    )

    return redirect('/admin/booking/booking/')


# ==========================================
# ADMIN CANCEL BOOKING
# ==========================================

def cancel_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    booking.status = 'Cancelled'

    booking.save()

    messages.success(
        request,
        'Booking berhasil dibatalkan.'
    )

    return redirect('/admin/booking/booking/')

# ==========================================
# AJAX CHECK SLOT
# ==========================================

def check_slot(request):

    field_id = request.GET.get('field_id')

    booking_date = request.GET.get('booking_date')

    booking_time = request.GET.get('booking_time')

    exists = Booking.objects.filter(
        field_id=field_id,
        booking_date=booking_date,
        booking_time=booking_time,
        status='Confirmed'
    ).exists()

    return JsonResponse({
        'exists': exists
    })