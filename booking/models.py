from django.db import models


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
        upload_to='fields/',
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

    customer_name = models.CharField(
        max_length=100
    )

    phone = models.CharField(
        max_length=20
    )

    field = models.ForeignKey(
        Field,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    booking_date = models.DateField()

    booking_time = models.TimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    # ==========================================
    # FITUR PEMBAYARAN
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
    # AUTO CANCEL BOOKING BENTROK
    # ==========================================

    def save(self, *args, **kwargs):

        super().save(*args, **kwargs)

        # Jika booking dikonfirmasi admin
        if self.status == 'Confirmed':

            Booking.objects.filter(
                field=self.field,
                booking_date=self.booking_date,
                booking_time=self.booking_time,
                status='Pending'
            ).exclude(
                id=self.id
            ).update(
                status='Cancelled'
            )