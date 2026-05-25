from django.contrib import admin
from .models import Field, Booking


@admin.register(Field)
class FieldAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'category',
        'price',
    )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'customer_name',
        'field',
        'booking_date',
        'booking_time',
        'status',
    )

    actions = ['confirm_booking']


    # ACTION APPROVE BOOKING
    def confirm_booking(self, request, queryset):

        for booking in queryset:

            # UBAH BOOKING TERPILIH MENJADI CONFIRMED
            booking.status = 'Confirmed'
            booking.save()

            # CANCEL BOOKING LAIN YANG BENTROK
            Booking.objects.filter(
                field=booking.field,
                booking_date=booking.booking_date,
                booking_time=booking.booking_time,
                status='Pending'
            ).exclude(
                id=booking.id
            ).update(
                status='Cancelled'
            )

    confirm_booking.short_description = (
        'Confirm selected bookings'
    )