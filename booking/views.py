from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib import messages

from django.http import JsonResponse

from django.contrib.auth.decorators import login_required

from .models import Field, Booking

from datetime import datetime, timedelta

from django.views.decorators.csrf import csrf_exempt

import json
import uuid


# ==========================================
# LANDING PAGE / DASHBOARD
# ==========================================

def home(request):

    # ==========================================
    # USER DASHBOARD
    # ==========================================

    if request.user.is_authenticated:

        bookings = Booking.objects.filter(
            user=request.user
        ).order_by('-created_at')

        total_booking = bookings.count()

        pending_booking = bookings.filter(
            status='Pending'
        ).count()

        confirmed_booking = bookings.filter(
            status='Confirmed'
        ).count()

        cancelled_booking = bookings.filter(
            status='Cancelled'
        ).count()

        total_spending = sum(
            booking.total_price
            for booking in bookings
        )

        upcoming_bookings = bookings[:5]

        return render(request, 'dashboard.html', {

            'bookings': upcoming_bookings,

            'total_booking': total_booking,

            'pending_booking': pending_booking,

            'confirmed_booking': confirmed_booking,

            'cancelled_booking': cancelled_booking,

            'total_spending': total_spending

        })

    # ==========================================
    # LANDING PAGE
    # ==========================================

    category = request.GET.get(
        'category'
    )

    if category:

        fields = Field.objects.filter(
            category=category
        )

    else:

        fields = Field.objects.all()

    bookings = Booking.objects.filter(
        status='Confirmed'
    ).order_by(
        'booking_date',
        'booking_time'
    )

    return render(request, 'landing.html', {

        'fields': fields,

        'bookings': bookings,

        'selected_category': category

    })


# ==========================================
# BOOKING PAGE
# ==========================================

@csrf_exempt
@login_required(login_url='/login/')
def booking_page(request):

    fields = Field.objects.all()

    # ==========================================
    # GET PAGE
    # ==========================================

    if request.method == 'GET':

        return render(request, 'booking.html', {
            'fields': fields
        })

    try:

        # ==========================================
        # FORM DATA
        # ==========================================

        customer_name = request.POST.get(
            'customer_name'
        )

        phone = request.POST.get(
            'phone'
        )

        payment_method = request.POST.get(
            'payment_method'
        )

        payment_proof = request.FILES.get(
            'payment_proof'
        )

        cart_data = request.POST.get(
            'cart_data'
        )

        # ==========================================
        # VALIDASI
        # ==========================================

        if not cart_data:

            messages.error(
                request,
                'Cart booking kosong.'
            )

            return redirect('booking')

        if not payment_method:

            messages.error(
                request,
                'Pilih metode pembayaran.'
            )

            return redirect('booking')

        if not payment_proof:

            messages.error(
                request,
                'Upload bukti pembayaran.'
            )

            return redirect('booking')

        # ==========================================
        # VALIDASI FILE
        # ==========================================

        allowed_types = [

            'image/jpeg',
            'image/jpg',
            'image/png'

        ]

        if payment_proof.content_type not in allowed_types:

            messages.error(
                request,
                'File harus JPG atau PNG.'
            )

            return redirect('booking')

        if payment_proof.size > 5 * 1024 * 1024:

            messages.error(
                request,
                'Ukuran gambar maksimal 5MB.'
            )

            return redirect('booking')

        # ==========================================
        # LOAD CART JSON
        # ==========================================

        cart_items = json.loads(
            cart_data
        )

        if len(cart_items) == 0:

            messages.error(
                request,
                'Belum ada booking.'
            )

            return redirect('booking')

        # ==========================================
        # GROUP ID
        # ==========================================

        booking_group = str(
            uuid.uuid4()
        )

        created_bookings = []

        total_checkout = 0

        # ==========================================
        # LOOP BOOKING
        # ==========================================

        for item in cart_items:

            field = get_object_or_404(
                Field,
                id=item['field_id']
            )

            booking_date = item[
                'booking_date'
            ]

            booking_time = item[
                'booking_time'
            ]

            duration = int(
                item['duration']
            )

            note = item.get(
                'note',
                ''
            )

            # ==========================================
            # CEK SLOT BENTROK
            # ==========================================

            confirmed_bookings = Booking.objects.filter(

                field=field,

                booking_date=booking_date,

                status='Confirmed'

            )

            new_start = datetime.strptime(
                booking_time,
                '%H:%M'
            )

            new_end = (
                new_start +
                timedelta(hours=duration)
            )

            overlap_exists = False

            for booking in confirmed_bookings:

                existing_start = datetime.combine(
                    datetime.today(),
                    booking.booking_time
                )

                existing_end = (
                    existing_start +
                    timedelta(hours=booking.duration)
                )

                overlap = (

                    new_start < existing_end and
                    new_end > existing_start

                )

                if overlap:

                    overlap_exists = True
                    break

            # ==========================================
            # JIKA BENTROK
            # ==========================================

            if overlap_exists:

                messages.error(
                    request,
                    f'{field.name} jam {booking_time} sudah penuh.'
                )

                continue

            # ==========================================
            # TOTAL HARGA
            # ==========================================

            total_price = (
                field.price * duration
            )

            total_checkout += total_price

            # ==========================================
            # CREATE BOOKING
            # ==========================================

            booking = Booking.objects.create(

                user=request.user,

                customer_name=(
                    customer_name
                    or request.user.username
                ),

                phone=(
                    phone or '-'
                ),

                field=field,

                booking_date=booking_date,

                booking_time=booking_time,

                duration=duration,

                total_price=total_price,

                note=note,

                payment_method=payment_method,

                payment_proof=payment_proof,

                status='Pending',

                booking_group=booking_group

            )

            created_bookings.append(
                booking
            )

        # ==========================================
        # JIKA SEMUA GAGAL
        # ==========================================

        if len(created_bookings) == 0:

            messages.error(
                request,
                'Semua booking gagal.'
            )

            return redirect('booking')

        # ==========================================
        # SUCCESS
        # ==========================================

        messages.success(
            request,
            f'Booking berhasil dibuat. '
            f'Total pembayaran Rp {total_checkout:,}'
        )

        # ==========================================
        # REDIRECT DETAIL
        # ==========================================

        first_booking = created_bookings[0]

        return redirect(
            'booking_detail',
            booking_id=first_booking.id
        )

    except Exception as e:

        print(e)

        messages.error(
            request,
            f'Terjadi error: {e}'
        )

        return redirect('booking')


# ==========================================
# DETAIL BOOKING
# ==========================================

@login_required(login_url='/login/')
def booking_detail(request, booking_id):

    booking = get_object_or_404(

        Booking,

        id=booking_id,

        user=request.user

    )

    # ==========================================
    # AMBIL SEMUA BOOKING DALAM 1 GROUP
    # ==========================================

    if booking.booking_group:

        related_bookings = Booking.objects.filter(

            booking_group=booking.booking_group,

            user=request.user

        ).order_by(
            'booking_date',
            'booking_time'
        )

    else:

        related_bookings = [booking]

    total_payment = sum(
        item.total_price
        for item in related_bookings
    )

    return render(request, 'booking_detail.html', {

        'booking': booking,

        'related_bookings': related_bookings,

        'total_payment': total_payment

    })


# ==========================================
# CEK STATUS BOOKING
# ==========================================

@login_required(login_url='/login/')
def check_booking(request):

    bookings = Booking.objects.filter(
        user=request.user
    ).order_by(
        '-created_at'
    )

    return render(request, 'check_booking.html', {
        'bookings': bookings
    })


# ==========================================
# RIWAYAT BOOKING
# ==========================================

@login_required(login_url='/login/')
def booking_history(request):

    bookings = Booking.objects.filter(
        user=request.user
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

    field_id = request.GET.get(
        'field_id'
    )

    booking_date = request.GET.get(
        'booking_date'
    )

    booking_time = request.GET.get(
        'booking_time'
    )

    duration = int(
        request.GET.get(
            'duration',
            1
        )
    )

    if (

        not field_id or
        not booking_date or
        not booking_time

    ):

        return JsonResponse({
            'exists': False
        })

    confirmed_bookings = Booking.objects.filter(

        field_id=field_id,

        booking_date=booking_date,

        status='Confirmed'

    )

    new_start = datetime.strptime(
        booking_time,
        '%H:%M'
    )

    new_end = (
        new_start +
        timedelta(hours=duration)
    )

    exists = False

    for booking in confirmed_bookings:

        existing_start = datetime.combine(
            datetime.today(),
            booking.booking_time
        )

        existing_end = (
            existing_start +
            timedelta(hours=booking.duration)
        )

        overlap = (

            new_start < existing_end and
            new_end > existing_start

        )

        if overlap:

            exists = True
            break

    return JsonResponse({
        'exists': exists
    })


# ==========================================
# GET BOOKED TIMES
# ==========================================

def get_booked_times(request):

    field_id = request.GET.get(
        'field_id'
    )

    booking_date = request.GET.get(
        'booking_date'
    )

    confirmed_bookings = Booking.objects.filter(

        field_id=field_id,

        booking_date=booking_date,

        status='Confirmed'

    )

    booked_times = []

    for booking in confirmed_bookings:

        start_time = datetime.combine(
            datetime.today(),
            booking.booking_time
        )

        for i in range(
            booking.duration
        ):

            booked_hour = (
                start_time +
                timedelta(hours=i)
            )

            booked_times.append(
                booked_hour.strftime('%H:%M')
            )

    return JsonResponse({
        'booked_times': booked_times
    })

# ==========================================
# ADMIN DASHBOARD CUSTOM
# ==========================================

@login_required(login_url='/login/')
def admin_dashboard(request):

    if not request.user.is_staff:

        return redirect('home')

    bookings = Booking.objects.all().order_by(
        '-created_at'
    )

    total_booking = bookings.count()

    pending_booking = bookings.filter(
        status='Pending'
    ).count()

    confirmed_booking = bookings.filter(
        status='Confirmed'
    ).count()

    cancelled_booking = bookings.filter(
        status='Cancelled'
    ).count()

    total_income = sum(

        booking.total_price

        for booking in bookings

        if booking.status == 'Confirmed'

    )

    return render(request, 'admin_dashboard.html', {

        'bookings': bookings,

        'total_booking': total_booking,

        'pending_booking': pending_booking,

        'confirmed_booking': confirmed_booking,

        'cancelled_booking': cancelled_booking,

        'total_income': total_income

    })


# ==========================================
# CONFIRM BOOKING ADMIN
# ==========================================

@login_required(login_url='/login/')
def admin_booking_confirm(request, booking_id):

    if not request.user.is_staff:

        return redirect('home')

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    booking.status = 'Confirmed'

    booking.save()

    messages.success(
        request,
        'Booking berhasil dikonfirmasi.'
    )

    return redirect('admin_dashboard')


# ==========================================
# CANCEL BOOKING ADMIN
# ==========================================

@login_required(login_url='/login/')
def admin_booking_cancel(request, booking_id):

    if not request.user.is_staff:

        return redirect('home')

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

    return redirect('admin_dashboard')

# ==========================================
# API - CREATE BOOKING
# ==========================================

@csrf_exempt
def api_create_booking(request):

    if request.method != 'POST':
        return JsonResponse({
            'status': 'fail',
            'message': 'Method tidak diizinkan'
        }, status=405)

    try:

        data = json.loads(request.body)

        field = Field.objects.get(
            id=data['field_id']
        )

        booking = Booking.objects.create(

            customer_name=data['customer_name'],

            phone=data['phone'],

            field=field,

            booking_date=data['booking_date'],

            booking_time=data['booking_time'],

            duration=data['duration'],

            total_price=field.price * int(data['duration']),

            status='Pending'

        )

        return JsonResponse({

            'status': 'success',

            'message': 'Booking berhasil dibuat',

            'data': {
                'booking_id': booking.id
            }

        }, status=201)

    except Exception as e:

        return JsonResponse({

            'status': 'fail',

            'message': str(e)

        }, status=400)
        
        # ==========================================
# API - GET ALL BOOKING
# ==========================================

def api_get_bookings(request):

    bookings = Booking.objects.all()

    data = []

    for booking in bookings:

        data.append({

            'id': booking.id,

            'customer_name': booking.customer_name,

            'phone': booking.phone,

            'field': booking.field.name,

            'booking_date': str(booking.booking_date),

            'booking_time': str(booking.booking_time),

            'status': booking.status

        })

    return JsonResponse({

        'status': 'success',

        'data': data

    })
    
    # ==========================================
# API - GET DETAIL BOOKING
# ==========================================

def api_get_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    return JsonResponse({

        'status': 'success',

        'data': {

            'id': booking.id,

            'customer_name': booking.customer_name,

            'phone': booking.phone,

            'field': booking.field.name,

            'booking_date': str(
                booking.booking_date
            ),

            'booking_time': str(
                booking.booking_time
            ),

            'duration': booking.duration,

            'status': booking.status

        }

    })
    
    # ==========================================
# API - UPDATE BOOKING
# ==========================================

@csrf_exempt
def api_update_booking(request, booking_id):

    if request.method != 'PUT':

        return JsonResponse({
            'message': 'Method tidak diizinkan'
        }, status=405)

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    data = json.loads(
        request.body
    )

    booking.customer_name = data.get(
        'customer_name',
        booking.customer_name
    )

    booking.phone = data.get(
        'phone',
        booking.phone
    )

    booking.save()

    return JsonResponse({

        'status': 'success',

        'message': 'Booking berhasil diperbarui'

    })
    
    # ==========================================
# API - DELETE BOOKING
# ==========================================

@csrf_exempt
def api_delete_booking(request, booking_id):

    if request.method != 'DELETE':

        return JsonResponse({
            'message': 'Method tidak diizinkan'
        }, status=405)

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    booking.delete()

    return JsonResponse({

        'status': 'success',

        'message': 'Booking berhasil dihapus'

    })