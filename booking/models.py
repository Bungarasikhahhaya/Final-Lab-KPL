from django.db import models
from django.contrib.auth.models import User

from datetime import datetime, timedelta
import uuid


# ==========================================
# MODEL LAPANGAN
# ==========================================

class Field(models.Model):

    CATEGORY_CHOICES = [
        ('Futsal', 'Futsal'),
        ('Badminton', 'Badminton'),
        ('Basket', 'Basket'),
    ]

    name = models.CharField(
        max_length=100
    )

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    price = models.IntegerField()

    image = models.ImageField(
        blank=True,
        null=True
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-id']

    def __str__(self):

        return self.name


# ==========================================
# MODEL BOOKING
# ==========================================

class Booking(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Cancelled', 'Cancelled'),
    ]

    PAYMENT_CHOICES = [
        ('Transfer', 'Transfer'),
        ('QRIS', 'QRIS'),
    ]

    # ==========================================
    # GROUP ID UNTUK MULTI BOOKING
    # ==========================================

    booking_group = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        db_index=True
    )

    # ==========================================
    # USER LOGIN
    # ==========================================

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings',
        blank=True,
        null=True
    )

    # ==========================================
    # DATA CUSTOMER
    # ==========================================

    customer_name = models.CharField(
        max_length=100
    )

    phone = models.CharField(
        max_length=20
    )

    # ==========================================
    # RELASI LAPANGAN
    # ==========================================

    field = models.ForeignKey(
        Field,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    # ==========================================
    # JADWAL BOOKING
    # ==========================================

    booking_date = models.DateField()

    booking_time = models.TimeField()

    # ==========================================
    # DURASI BOOKING
    # ==========================================

    duration = models.IntegerField(
        default=1
    )

    # ==========================================
    # TOTAL HARGA
    # ==========================================

    total_price = models.IntegerField(
        default=0
    )

    # ==========================================
    # STATUS BOOKING
    # ==========================================

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    # ==========================================
    # PEMBAYARAN
    # ==========================================

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        blank=True,
        null=True
    )

    payment_proof = models.ImageField(
        upload_to='payments/',
        blank=True,
        null=True
    )

    # ==========================================
    # CATATAN USER
    # ==========================================

    note = models.TextField(
        blank=True,
        null=True
    )

    # ==========================================
    # TIMESTAMP
    # ==========================================

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):

        return (
            f'{self.customer_name} | '
            f'{self.field.name} | '
            f'{self.booking_date} | '
            f'{self.booking_time}'
        )

    # ==========================================
    # HITUNG TOTAL HARGA
    # ==========================================

    def calculate_total_price(self):

        return self.field.price * self.duration

    # ==========================================
    # GET END TIME
    # ==========================================

    def get_end_time(self):

        start = datetime.combine(
            datetime.today(),
            self.booking_time
        )

        end = start + timedelta(
            hours=self.duration
        )

        return end.time()

    # ==========================================
    # SAVE BOOKING
    # ==========================================

    def save(self, *args, **kwargs):

        # ==========================================
        # AUTO TOTAL HARGA
        # ==========================================

        self.total_price = (
            self.calculate_total_price()
        )

        super().save(*args, **kwargs)

        # ==========================================
        # AUTO CANCEL BOOKING BENTROK
        # ==========================================

        if self.status == 'Confirmed':

            pending_bookings = Booking.objects.filter(

                field=self.field,

                booking_date=self.booking_date,

                status='Pending'

            ).exclude(
                id=self.id
            )

            current_start = datetime.combine(
                datetime.today(),
                self.booking_time
            )

            current_end = (
                current_start +
                timedelta(hours=self.duration)
            )

            for booking in pending_bookings:

                booking_start = datetime.combine(
                    datetime.today(),
                    booking.booking_time
                )

                booking_end = (
                    booking_start +
                    timedelta(hours=booking.duration)
                )

                # ==========================================
                # CEK APAKAH WAKTU BENTROK
                # ==========================================

                overlap = (

                    current_start < booking_end and
                    current_end > booking_start

                )

                if overlap:

                    booking.status = 'Cancelled'

                    booking.save(
                        update_fields=['status']
                    )