
from django.db import models
import random
import string
from django.utils import timezone
import uuid
from decimal import Decimal
from django.contrib.auth.models import AbstractUser
from django.conf import settings

import os

class User(AbstractUser):
    date_joined = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='users/', null=True, blank=True)
        
    def __str__(self):
        return self.username

    class Meta:
        app_label = 'estate'


# class Realtor(models.Model):
#     # Profile Information
#     first_name = models.CharField(max_length=100)
#     last_name = models.CharField(max_length=100)
#     email = models.EmailField(unique=True)
#     phone = models.CharField(max_length=20)
#     image = models.ImageField(upload_to='realtors/', blank=True, null=True)
#     address = models.CharField(max_length=255)
#     country = models.CharField(max_length=100)
    
#     # Banking Details
#     account_number = models.CharField(max_length=50)
#     bank_name = models.CharField(max_length=100)
    
#     # Referral System
#     referral_code = models.CharField(max_length=8, unique=True)
#     sponsor_code = models.CharField(max_length=8, blank=True, null=True)
#     sponsor = models.ForeignKey('self', on_delete=models.SET_NULL, blank=True, null=True, related_name='referrals')
    
#     # Commission Tracking
#     total_commission = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
#     paid_commission = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
#     # Timestamps
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
    
#     @property
#     def unpaid_commission(self):
#         """Calculate unpaid commission amount"""
#         return self.total_commission - self.paid_commission
    
#     @property
#     def full_name(self):
#         """Return the realtor's full name"""
#         return f"{self.first_name} {self.last_name}"
    
#     def save(self, *args, **kwargs):
#         # Generate unique referral code for new realtors
#         if not self.referral_code:
#             self.referral_code = self._generate_unique_code()
        
#         # Link to sponsor if sponsor_code is provided
#         if self.sponsor_code and not self.sponsor:
#             try:
#                 self.sponsor = Realtor.objects.get(referral_code=self.sponsor_code)
#             except Realtor.DoesNotExist:
#                 pass  # Handle invalid sponsor code (could log this)
                
#         super().save(*args, **kwargs)
    
#     def _generate_unique_code(self):
#         """Generate a unique 8-digit numeric referral code"""
#         while True:
#             # Generate 8-digit numeric code
#             code = ''.join(random.choices(string.digits, k=8))
#             # Check if code already exists
#             if not Realtor.objects.filter(referral_code=code).exists():
#                 return code
    
#     def __str__(self):
#         return self.full_name




class Realtor(models.Model):
    # Status choices
    STATUS_CHOICES = [
        ('regular', 'Regular Realtor'),
        ('executive', 'Executive Realtor'),
    ]
    
    # Profile Information
    first_name = models.CharField(max_length=100,blank=True, null=True)
    last_name = models.CharField(max_length=100,blank=True, null=True)
    email = models.EmailField(unique=True, blank=True, null=True)
    phone = models.CharField(max_length=20,blank=True, null=True)
    image = models.ImageField(upload_to='realtors/', blank=True, null=True)
    address = models.CharField(max_length=255,blank=True, null=True)
    country = models.CharField(max_length=100,blank=True, null=True)
    
    # Status field - can be changed by admin
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='regular',
        help_text="Realtor status - can be changed by admin"
    )
    
    # Banking Details
    account_number = models.CharField(max_length=50,blank=True, null=True)
    bank_name = models.CharField(max_length=100,blank=True, null=True)
    account_name = models.CharField(max_length=100,blank=True, null=True)
    
    
    # Referral System
    referral_code = models.CharField(max_length=8, unique=True)
    sponsor_code = models.CharField(max_length=8, blank=True, null=True)
    sponsor = models.ForeignKey('self', on_delete=models.SET_NULL, blank=True, null=True, related_name='referrals')
    
    # Commission Tracking
    total_commission = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    paid_commission = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    @property
    def unpaid_commission(self):
        """Calculate unpaid commission amount"""
        return self.total_commission - self.paid_commission
    
    @property
    def full_name(self):
        """Return the realtor's full name"""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def is_executive(self):
        """Check if realtor is an executive"""
        return self.status == 'executive'
    
    # @property
    # def status_display(self):
    #     """Return human-readable status"""
    #     return dict(self.STATUS_CHOICES)[self.status]
    @property
    def status_display(self):
        """Return human-readable status"""
        status_dict = dict(self.STATUS_CHOICES)
        return status_dict.get(self.status, self.status.title())
    
    @property
    def image_url(self):
        """Return image URL or default image URL"""
        if self.image and hasattr(self.image, 'url'):
            return self.image.url
        else:
            from django.conf import settings
            return f"{settings.STATIC_URL}user/images/default_profile.jpg"
        
    def promote_to_executive(self):
        """Promote realtor to executive status"""
        self.status = 'executive'
        self.save()
    
    def demote_to_regular(self):
        """Demote realtor to regular status"""
        self.status = 'regular'
        self.save()
    
    def save(self, *args, **kwargs):
        # Generate unique referral code for new realtors
        if not self.referral_code:
            self.referral_code = self._generate_unique_code()
        
        # Link to sponsor if sponsor_code is provided
        if self.sponsor_code and not self.sponsor:
            try:
                self.sponsor = Realtor.objects.get(referral_code=self.sponsor_code)
            except Realtor.DoesNotExist:
                pass  # Handle invalid sponsor code (could log this)
                
        super().save(*args, **kwargs)
    
    def _generate_unique_code(self):
        """Generate a unique 8-digit numeric referral code"""
        while True:
            # Generate 8-digit numeric code
            code = ''.join(random.choices(string.digits, k=8))
            # Check if code already exists
            if not Realtor.objects.filter(referral_code=code).exists():
                return code
    
    class Meta:
        ordering = ['status', 'last_name', 'first_name']  # Executive realtors first
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['referral_code']),
        ]
    
    def __str__(self):
        return f"{self.full_name} ({self.status_display})"




class Commission(models.Model):
    """Model to track individual commission transactions"""
    realtor = models.ForeignKey(Realtor, on_delete=models.CASCADE, related_name='commissions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255)  # e.g., "Commission for Property XYZ sale"
    property_reference = models.CharField(max_length=100, blank=True, null=True)  # Reference to property sold
    is_paid = models.BooleanField(default=False)
    paid_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def mark_as_paid(self):
        """Mark this commission as paid and update the realtor's paid_commission"""
        if not self.is_paid:
            self.is_paid = True
            self.paid_date = timezone.now()
            self.save()
            
            # Update realtor's paid commission
            self.realtor.paid_commission += self.amount
            self.realtor.save()
    
    def __str__(self):
        status = "Paid" if self.is_paid else "Unpaid"
        return f"{self.realtor.full_name} - ${self.amount} ({status})"


class Property(models.Model):
    STATES_CHOICES = [
        ('abia', 'Abia'),
        ('adamawa', 'Adamawa'),
        ('akwa_ibom', 'Akwa Ibom'),
        ('anambra', 'Anambra'),
        ('bauchi', 'Bauchi'),
        ('bayelsa', 'Bayelsa'),
        ('benue', 'Benue'),
        ('borno', 'Borno'),
        ('cross_river', 'Cross River'),
        ('delta', 'Delta'),
        ('ebonyi', 'Ebonyi'),
        ('edo', 'Edo'),
        ('ekiti', 'Ekiti'),
        ('enugu', 'Enugu'),
        ('fct', 'Federal Capital Territory'),
        ('gombe', 'Gombe'),
        ('imo', 'Imo'),
        ('jigawa', 'Jigawa'),
        ('kaduna', 'Kaduna'),
        ('kano', 'Kano'),
        ('katsina', 'Katsina'),
        ('kebbi', 'Kebbi'),
        ('kogi', 'Kogi'),
        ('kwara', 'Kwara'),
        ('lagos', 'Lagos'),
        ('nasarawa', 'Nasarawa'),
        ('niger', 'Niger'),
        ('ogun', 'Ogun'),
        ('ondo', 'Ondo'),
        ('osun', 'Osun'),
        ('oyo', 'Oyo'),
        ('plateau', 'Plateau'),
        ('rivers', 'Rivers'),
        ('sokoto', 'Sokoto'),
        ('taraba', 'Taraba'),
        ('yobe', 'Yobe'),
        ('zamfara', 'Zamfara'),
    ]
    
    name = models.CharField(max_length=255,blank=True, null=True)
    description = models.TextField()
    location = models.CharField(max_length=100, choices=STATES_CHOICES)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Properties"



# class PropertySale(models.Model):
#     PROPERTY_TYPE_CHOICES = [
#         ('building', 'Building Property'),
#         ('land', 'Land'),
#     ]
    
#     PAYMENT_PLAN_CHOICES = [
#         ('outright', 'Outright Purchase'),
#         ('3_months', '3 Months Plan'),
#         ('6_months', '6 Months Plan'),
#     ]
    
#     MARITAL_STATUS_CHOICES = [
#         ('single', 'Single'),
#         ('married', 'Married'),
#         ('divorced', 'Divorced'),
#         ('widowed', 'Widowed'),
#     ]
    
#     ID_TYPE_CHOICES = [
#         ('national_id', 'National ID'),
#         ('intl_passport', 'International Passport'),
#         ('drivers_license', 'Driver\'s License'),
#         ('voters_card', 'Voter\'s Card'),
#     ]
    
#     # Generate a unique reference number
#     def generate_reference_number():
#         return ''.join(uuid.uuid4().hex[:12].upper())
    
#     reference_number = models.CharField(max_length=12, default=generate_reference_number, unique=True, editable=False)
#     description = models.TextField(max_length=255)
#     property_type = models.CharField(max_length=10, choices=PROPERTY_TYPE_CHOICES)
#     property_item = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='sales')  # Renamed from 'property'
#     quantity = models.PositiveIntegerField(help_text="Number of plots or buildings")
    
#     # Client information
#     client_name = models.CharField(max_length=255, blank=True, null=True)
#     client_address = models.TextField( blank=True, null=True)
#     client_phone = models.CharField(max_length=20, blank=True, null=True)
#     client_email = models.EmailField(max_length=255, blank=True, null=True)
#     # Add to client information section
#     client_picture = models.ImageField(upload_to='client_pictures/', blank=True, null=True, )

    
    
#     # Client additional information
#     marital_status = models.CharField(max_length=10, choices=MARITAL_STATUS_CHOICES, default='single')
#     spouse_name = models.CharField(max_length=255, blank=True, null=True)
#     spouse_phone = models.CharField(max_length=20, blank=True, null=True)
    
#     # Client identification
#     id_type = models.CharField(max_length=15, choices=ID_TYPE_CHOICES, blank=True, null=True)
#     id_number = models.CharField(max_length=50, blank=True, null=True)
    
#     # Plot development timeline
#     plot_development_start_date = models.DateField(blank=True, null=True)
#     plot_development_expiry_date = models.DateField(blank=True, null=True)
    
#     # Client origin
#     lga_of_origin = models.CharField(max_length=100, blank=True, null=True)
#     town_of_origin = models.CharField(max_length=100, blank=True, null=True)
#     state_of_origin = models.CharField(max_length=100, blank=True, null=True)
    
#     # Client bank details
#     bank_name = models.CharField(max_length=255, blank=True, null=True)
#     account_number = models.CharField(max_length=20, blank=True, null=True)
#     account_name = models.CharField(max_length=255, blank=True, null=True)
    
#     # Next of kin information
#     next_of_kin_name = models.CharField(max_length=255, blank=True, null=True)
#     next_of_kin_address = models.TextField( blank=True, null=True)
#     next_of_kin_phone = models.CharField(max_length=20, blank=True, null=True)
    
#     # Pricing information
#     original_price = models.DecimalField(max_digits=12, decimal_places=2)
#     selling_price = models.DecimalField(max_digits=12, decimal_places=2)
#     amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
#     discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
#     # Payment plan
#     payment_plan = models.CharField(max_length=10, choices=PAYMENT_PLAN_CHOICES, default='outright')
    
#     # Realtor and commission tracking
#     realtor = models.ForeignKey(Realtor, on_delete=models.CASCADE, related_name='sales')
#     realtor_commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
#     sponsor_commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
#     upline_commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
#     # Timestamps
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
    
#     def __str__(self):
#         return f"{self.reference_number} - {self.client_name}"
    
#     @property
#     def balance_due(self):
#         """Calculate the remaining balance to be paid"""
#         return self.selling_price - self.amount_paid
    
#     @property
#     def is_fully_paid(self):
#         """Check if the property is fully paid for"""
#         return self.balance_due <= Decimal('0')
    
#     def calculate_commission(self):
#         """Calculate and distribute commission based on the amount paid"""
#         if self.amount_paid <= Decimal('0'):
#             return
        
#         # Get the previously paid amount before this update
#         try:
#             previous_paid = PropertySale.objects.get(pk=self.pk).amount_paid if self.pk else Decimal('0')
#         except PropertySale.DoesNotExist:
#             previous_paid = Decimal('0')
        
#         # Only calculate commission on the new payment amount
#         new_payment_amount = self.amount_paid - previous_paid
        
#         if new_payment_amount <= Decimal('0'):
#             return
        
#         # Calculate commission amounts based on the new payment amount only
#         realtor_commission = (new_payment_amount * self.realtor_commission_percentage) / Decimal('100')
        
#         # Create commission for the selling realtor
#         Commission.objects.create(
#             realtor=self.realtor,
#             amount=realtor_commission,
#             description=f"Commission for property sale {self.reference_number}",
#             property_reference=self.reference_number
#         )
        
#         # Add to realtor's total commission
#         self.realtor.total_commission += realtor_commission
#         self.realtor.save(update_fields=['total_commission'])
        
#         # Process sponsor commission if exists
#         if self.realtor.sponsor and self.sponsor_commission_percentage > Decimal('0'):
#             sponsor_commission = (new_payment_amount * self.sponsor_commission_percentage) / Decimal('100')
            
#             Commission.objects.create(
#                 realtor=self.realtor.sponsor,
#                 amount=sponsor_commission,
#                 description=f"Sponsor commission for property sale {self.reference_number}",
#                 property_reference=self.reference_number
#             )
            
#             self.realtor.sponsor.total_commission += sponsor_commission
#             self.realtor.sponsor.save(update_fields=['total_commission'])
            
#             # Process upline commission if exists
#             if self.realtor.sponsor.sponsor and self.upline_commission_percentage > Decimal('0'):
#                 upline_commission = (new_payment_amount * self.upline_commission_percentage) / Decimal('100')
                
#                 Commission.objects.create(
#                     realtor=self.realtor.sponsor.sponsor,
#                     amount=upline_commission,
#                     description=f"Upline commission for property sale {self.reference_number}",
#                     property_reference=self.reference_number
#                 )
                
#                 self.realtor.sponsor.sponsor.total_commission += upline_commission
#                 self.realtor.sponsor.sponsor.save(update_fields=['total_commission'])
    
#     def save(self, *args, **kwargs):
#         is_new = self.pk is None
#         old_amount_paid = Decimal('0')
        
#         if not is_new:
#             try:
#                 old_instance = PropertySale.objects.get(pk=self.pk)
#                 old_amount_paid = old_instance.amount_paid
#             except PropertySale.DoesNotExist:
#                 pass
        
#         super().save(*args, **kwargs)
        
#         # Check if amount_paid has changed
#         if is_new or old_amount_paid != self.amount_paid:
#             self.calculate_commission()


class PropertySale(models.Model):
    PROPERTY_TYPE_CHOICES = [
        ('building', 'Building Property'),
        ('land', 'Land'),
    ]
    
    PAYMENT_PLAN_CHOICES = [
        ('outright', 'Outright Purchase'),
        ('3_months', '3 Months Plan'),
        ('6_months', '6 Months Plan'),
    ]
    
    MARITAL_STATUS_CHOICES = [
        ('single', 'Single'),
        ('married', 'Married'),
        ('divorced', 'Divorced'),
        ('widowed', 'Widowed'),
    ]
    
    ID_TYPE_CHOICES = [
        ('national_id', 'National ID'),
        ('intl_passport', 'International Passport'),
        ('drivers_license', 'Driver\'s License'),
        ('voters_card', 'Voter\'s Card'),
    ]
    
    # Generate a unique reference number
    def generate_reference_number():
        return ''.join(uuid.uuid4().hex[:12].upper())
    
    reference_number = models.CharField(max_length=12, default=generate_reference_number, unique=True, editable=False)
    description = models.TextField(max_length=255, blank=True, default='')
    property_type = models.CharField(max_length=10, choices=PROPERTY_TYPE_CHOICES)
    property_item = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='sales')  # Renamed from 'property'
    quantity = models.PositiveIntegerField(help_text="Number of plots or buildings")
    
    # Client information
    client_name = models.CharField(max_length=255, blank=True, null=True)
    client_address = models.TextField( blank=True, null=True)
    client_phone = models.CharField(max_length=20, blank=True, null=True)
    client_email = models.EmailField(max_length=255, blank=True, null=True)
    # Add to client information section
    client_picture = models.ImageField(upload_to='client_pictures/', blank=True, null=True, )

    
    
    # Client additional information
    marital_status = models.CharField(max_length=10, choices=MARITAL_STATUS_CHOICES, blank=True, null=True)
    spouse_name = models.CharField(max_length=255, blank=True, null=True)
    spouse_phone = models.CharField(max_length=20, blank=True, null=True)
    
    # Client identification
    id_type = models.CharField(max_length=15, choices=ID_TYPE_CHOICES, blank=True, null=True)
    id_number = models.CharField(max_length=50, blank=True, null=True)
    
    # Plot development timeline
    plot_development_start_date = models.DateField(blank=True, null=True)
    plot_development_expiry_date = models.DateField(blank=True, null=True)
    # ADD THIS NEW FIELD
    is_developed = models.BooleanField(default=False, help_text="Mark as True when client has developed the property")
    
    # Client origin
    lga_of_origin = models.CharField(max_length=100, blank=True, null=True)
    town_of_origin = models.CharField(max_length=100, blank=True, null=True)
    state_of_origin = models.CharField(max_length=100, blank=True, null=True)
    
    # Client bank details
    bank_name = models.CharField(max_length=255, blank=True, null=True)
    account_number = models.CharField(max_length=20, blank=True, null=True)
    account_name = models.CharField(max_length=255, blank=True, null=True)
    
    # Next of kin information
    next_of_kin_name = models.CharField(max_length=255, blank=True, null=True)
    next_of_kin_address = models.TextField( blank=True, null=True)
    next_of_kin_phone = models.CharField(max_length=20, blank=True, null=True)
    
    # Pricing information
    original_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Payment plan
    payment_plan = models.CharField(max_length=10, choices=PAYMENT_PLAN_CHOICES, default='outright')
    
    # Realtor and commission tracking
    realtor = models.ForeignKey(Realtor, on_delete=models.CASCADE, related_name='sales')
    realtor_commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    sponsor_commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    upline_commission_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Track who created this sale (store name only to avoid foreign key issues)
    created_by_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name='Created By',
        help_text='Name of the person who registered this property sale'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.reference_number} - {self.client_name}"
    
    @property
    def balance_due(self):
        """Calculate the remaining balance to be paid"""
        return self.selling_price - self.amount_paid
    
    @property
    def is_fully_paid(self):
        """Check if the property is fully paid for"""
        return self.balance_due <= Decimal('0')
    
    # ADD THIS NEW PROPERTY METHOD
    @property
    def development_status(self):
        """
        Get the development status based on timeline and development flag
        Returns: 'developed', 'expired', 'expiring', 'valid', or 'no_timeline'
        """
        from django.utils import timezone
        from datetime import timedelta
        
        # If already developed, return developed status
        if self.is_developed:
            return 'developed'
        
        # If no expiry date set, return no timeline
        if not self.plot_development_expiry_date:
            return 'no_timeline'
        
        today = timezone.now().date()
        expiry_date = self.plot_development_expiry_date
        
        # If expired
        if today > expiry_date:
            return 'expired'
        
        # If expiring within 30 days
        days_to_expiry = (expiry_date - today).days
        if days_to_expiry <= 180:
            return 'expiring'
        
        # If still valid
        return 'valid'
    
    @property 
    def development_status_display(self):
        """Get human readable development status"""
        status_map = {
            'developed': 'Developed',
            'expired': 'Timeline Expired',
            'expiring': 'Expiring Soon',
            'valid': 'Timeline Valid',
            'no_timeline': 'No Timeline Set'
        }
        return status_map.get(self.development_status, 'Unknown')
    
    @property
    def development_status_class(self):
        """Get CSS class for development status styling"""
        status_class_map = {
            'developed': 'badge-success',
            'expired': 'badge-danger', 
            'expiring': 'badge-warning',
            'valid': 'badge-info',
            'no_timeline': 'badge-secondary'
        }
        return status_class_map.get(self.development_status, 'badge-secondary')
    
    def calculate_commission(self):
        """Calculate and distribute commission based on the amount paid"""
        # Ensure we have a PK before calculating commissions
        if not self.pk:
            raise ValueError("PropertySale must have a primary key before calculating commissions")
        
        if self.amount_paid <= Decimal('0'):
            return
        
        # Validate that realtor has a PK
        if not self.realtor or not self.realtor.pk:
            raise ValueError("Realtor must have a primary key before calculating commissions")
        
        # Get the previously paid amount before this update
        try:
            previous_paid = PropertySale.objects.get(pk=self.pk).amount_paid if self.pk else Decimal('0')
        except PropertySale.DoesNotExist:
            previous_paid = Decimal('0')
        
        # Only calculate commission on the new payment amount
        new_payment_amount = self.amount_paid - previous_paid
        
        if new_payment_amount <= Decimal('0'):
            return
        
        # Calculate commission amounts based on the new payment amount only
        realtor_commission = (new_payment_amount * self.realtor_commission_percentage) / Decimal('100')
        
        # Create commission for the selling realtor
        Commission.objects.create(
            realtor=self.realtor,
            amount=realtor_commission,
            description=f"Commission for property sale {self.reference_number}",
            property_reference=self.reference_number
        )
        
        # Add to realtor's total commission
        self.realtor.total_commission += realtor_commission
        self.realtor.save(update_fields=['total_commission'])
        
        # Process sponsor commission if exists
        if self.realtor.sponsor and self.realtor.sponsor.pk and self.sponsor_commission_percentage > Decimal('0'):
            sponsor_commission = (new_payment_amount * self.sponsor_commission_percentage) / Decimal('100')
            
            Commission.objects.create(
                realtor=self.realtor.sponsor,
                amount=sponsor_commission,
                description=f"Sponsor commission for property sale {self.reference_number}",
                property_reference=self.reference_number
            )
            
            self.realtor.sponsor.total_commission += sponsor_commission
            self.realtor.sponsor.save(update_fields=['total_commission'])
            
            # Process upline commission if exists
            if self.realtor.sponsor.sponsor and self.realtor.sponsor.sponsor.pk and self.upline_commission_percentage > Decimal('0'):
                upline_commission = (new_payment_amount * self.upline_commission_percentage) / Decimal('100')
                
                Commission.objects.create(
                    realtor=self.realtor.sponsor.sponsor,
                    amount=upline_commission,
                    description=f"Upline commission for property sale {self.reference_number}",
                    property_reference=self.reference_number
                )
                
                self.realtor.sponsor.sponsor.total_commission += upline_commission
                self.realtor.sponsor.sponsor.save(update_fields=['total_commission'])
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        old_amount_paid = Decimal('0')
        
        if not is_new:
            try:
                old_instance = PropertySale.objects.get(pk=self.pk)
                old_amount_paid = old_instance.amount_paid
            except PropertySale.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)
        
        # Check if amount_paid has changed and calculate commission
        if is_new or old_amount_paid != self.amount_paid:
            try:
                self.calculate_commission()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error calculating commission for PropertySale {self.pk}: {str(e)}")



class Payment(models.Model):
    property_sale = models.ForeignKey(PropertySale, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateTimeField(blank=True,null=True)
    payment_method = models.CharField(max_length=50, default='Cash')
    reference = models.CharField(max_length=255, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)
    
    
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # Only update the property sale's amount_paid if this is a new payment
        if is_new:
            # Use update() to avoid triggering PropertySale.save() chain
            # which causes double commission calculations and ID issues
            total_payments = Payment.objects.filter(
                property_sale=self.property_sale
            ).aggregate(
                models.Sum('amount')
            )['amount__sum'] or Decimal('0')
            
            # Direct database update — no model save(), no commission recalculation
            PropertySale.objects.filter(pk=self.property_sale.pk).update(
                amount_paid=total_payments
            )
            # Refresh the in-memory instance
            self.property_sale.refresh_from_db()
    
    
   

# class FormUpload(models.Model):
#     """Model for storing uploaded forms that can be downloaded from the frontend"""
#     name = models.CharField(max_length=255)
#     description = models.TextField(blank=True, null=True)
#     form_file = models.FileField(upload_to='forms/')
#     created_at = models.DateTimeField(default=timezone.now)
#     updated_at = models.DateTimeField(auto_now=True)
    
#     @property
#     def file_type(self):
#         """Returns the file extension of the uploaded form"""
#         _, extension = os.path.splitext(self.form_file.name)
#         return extension.upper()[1:] if extension else 'N/A'
    
#     def __str__(self):
#         return self.name
    
#     class Meta:
#         ordering = ['-created_at']
#         verbose_name = 'Form Upload'
#         verbose_name_plural = 'Form Uploads'

class FormUpload(models.Model):
    """Model for storing uploaded forms that can be downloaded from the frontend"""
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    form_file = models.FileField(upload_to='forms/', blank=False, null=False)  # Make required
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    

    
    @property
    def file_type(self):
        """Returns the file extension of the uploaded form"""
        if not self.form_file or getattr(self.form_file, 'name', None) is None:
            return 'N/A'
        try:
            _, extension = os.path.splitext(self.form_file.name)
            return extension.upper()[1:] if extension else 'N/A'
        except Exception:
            return 'N/A'
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Form Upload'
        verbose_name_plural = 'Form Uploads'
        
        
        

class General(models.Model):
    
    # Company Bank Information
    company_bank_name = models.CharField(max_length=150,blank=True, null=True)
    company_account_name = models.CharField(max_length=150, blank=True, null=True)
    company_account_number = models.CharField(max_length=150, blank=True, null=True)
    # phone = models.CharField(max_length=20)
    

    def __str__(self):
            return self.company_bank_name
        
        
        
# ==============================================================================

class EstateImage(models.Model):
    """Model for storing estate slider images displayed on the frontend"""
    
    ESTATE_CHOICES = [
        ('redan_city', 'REDAN CITY'),
        ('canaan_city', 'CANAAN CITY ESTATE'),
        ('vatican_garden', 'VATICAN GARDEN'),
    ]
    
    estate = models.CharField(max_length=20, choices=ESTATE_CHOICES)
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='estate_images/')
    order = models.PositiveIntegerField(default=0, help_text="Display order in slider")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)


    
    class Meta:
        ordering = ['estate', 'order', '-created_at']
        verbose_name = 'Estate Image'
        verbose_name_plural = 'Estate Images'
    
    def __str__(self):
        return f"{self.get_estate_display()} - {self.title}"
    
    
    # =============================
    
class Gallery(models.Model):
    """Model for storing gallery images displayed on the frontend"""
    
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='gallery/')
    order = models.PositiveIntegerField(default=0, help_text="Display order in gallery")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)


    
    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = 'Gallery Image'
        verbose_name_plural = 'Gallery Images'
    
    def __str__(self):
        return self.title if self.title else f"Gallery Image {self.id}"
    
    
    

class SecretaryAdmin(models.Model):
    """Model for secretary admin accounts"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField()
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_secretaries')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Secretary Admin'
        verbose_name_plural = 'Secretary Admins'
        
    def __str__(self):
        return f"{self.full_name} - {self.email}"


# ==============================================================================
# CMS: EDITABLE ESTATES AND SITE PAGES (managed from the admin dashboard)
# ==============================================================================

class Estate(models.Model):
    """An estate shown on the public website. Fully editable from the dashboard."""

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    location = models.CharField(max_length=200, blank=True)
    summary = models.CharField(
        max_length=300, blank=True,
        help_text="Short line shown on the estate card",
    )
    content = models.TextField(blank=True, help_text="Rich text write-up (HTML)")
    price = models.CharField(
        max_length=200, blank=True,
        help_text="Free text, e.g. 'From N2,500,000 per plot'",
    )
    KIND_CHOICES = [('estate', 'Estate'), ('building', 'Building for sale')]
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default='estate', db_index=True)
    # Building-for-sale details (only used when kind == 'building')
    bedrooms = models.CharField(max_length=30, blank=True)
    bathrooms = models.CharField(max_length=30, blank=True)
    building_size = models.CharField(max_length=80, blank=True, help_text="e.g. 229.7 sqm")
    STATUS_CHOICES = [('available', 'Available'), ('reserved', 'Reserved'), ('sold', 'Sold')]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='available')
    LAYOUT_CHOICES = [('free', 'Free writing (editor)'), ('guided', 'Guided form (boxes)')]
    layout_mode = models.CharField(max_length=10, choices=LAYOUT_CHOICES, default='free')
    # Guided form fields (used when layout_mode == 'guided')
    headline = models.CharField(max_length=200, blank=True)
    intro = models.TextField(blank=True)
    features = models.JSONField(default=list, blank=True)    # ["Gated entrance", ...]
    plots = models.JSONField(default=list, blank=True)       # [{"size": "", "price": "", "plan": ""}, ...]
    documents = models.JSONField(default=list, blank=True)   # ["Deed of assignment", ...]
    points = models.JSONField(default=list, blank=True)      # side panel checkmarks; empty = defaults
    video_url = models.URLField(blank=True, help_text="YouTube or Vimeo link")
    video_file = models.FileField(upload_to='estates/videos/', blank=True, null=True)
    cover_image = models.ImageField(upload_to='estates/covers/', blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            base = slugify(self.name) or 'estate'
            slug, n = base, 2
            while Estate.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def is_building(self):
        return self.kind == 'building'

    @property
    def plots_has_plan(self):
        return any((r.get('plan') or '').strip() for r in (self.plots or []))

    @property
    def has_details(self):
        if self.layout_mode == 'guided':
            return bool(self.headline or self.intro or self.features or self.plots or self.documents)
        return bool(self.content)

    @property
    def state_key(self):
        """Filter key for the estates page, taken from the location text."""
        t = f"{self.location} {self.name}".lower()
        for key, words in (("enugu", ("enugu",)), ("imo", ("owerri", "imo", "obinze")), ("anambra", ("anambra", "igbariam", "awka")), ("delta", ("asaba", "delta")), ("ebonyi", ("ebonyi", "ishiagu"))):
            if any(w in t for w in words):
                return key
        return "other"

    @property
    def video_embed_url(self):
        """Turn a YouTube/Vimeo watch link into an embeddable URL."""
        import re
        url = self.video_url or ''
        m = re.search(r'(?:youtu\.be/|youtube\.com/(?:watch\?v=|embed/|shorts/))([\w-]{11})', url)
        if m:
            return f"https://www.youtube.com/embed/{m.group(1)}"
        m = re.search(r'vimeo\.com/(\d+)', url)
        if m:
            return f"https://player.vimeo.com/video/{m.group(1)}"
        return ''


class EstateMedia(models.Model):
    """A picture or flyer belonging to an estate."""

    KIND_CHOICES = [('image', 'Picture'), ('flyer', 'Flyer')]

    estate = models.ForeignKey(Estate, on_delete=models.CASCADE, related_name='media')
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default='image')
    file = models.FileField(upload_to='estates/media/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.estate.name} - {self.get_kind_display()}"

    @property
    def is_pdf(self):
        return self.file.name.lower().endswith('.pdf')


class SitePage(models.Model):
    """A simple editable content page (e.g. Vigor Partnership)."""

    slug = models.SlugField(max_length=100, unique=True)
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True, help_text="Rich text (HTML)")
    video_file = models.FileField(upload_to='pages/videos/', blank=True, null=True)
    video_title = models.CharField(max_length=150, blank=True)
    video_description = models.CharField(max_length=300, blank=True, help_text="Short description shown beside the video")
    proposal_file = models.FileField(upload_to='pages/proposals/', blank=True, null=True)
    proposal_title = models.CharField(max_length=150, blank=True, help_text="Label for the downloadable proposal/profile")
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class VigorInquiry(models.Model):
    """Partnership interest submission from the VIGOR page."""

    PARTNERSHIP_CHOICES = [
        ('developer', 'Developer-to-Developer Partnership'),
        ('grassroot', 'Grassroots Investment Partnership'),
        ('landowner', 'Landowner Joint Venture Development'),
    ]

    reviewed = models.BooleanField(default=False)
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    partnership_type = models.CharField(max_length=30, choices=PARTNERSHIP_CHOICES)
    organization = models.CharField(max_length=150, blank=True)
    location = models.CharField(max_length=150, blank=True)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'VIGOR Inquiry'
        verbose_name_plural = 'VIGOR Inquiries'

    def __str__(self):
        return f"{self.full_name} - {self.get_partnership_type_display()}"


class Testimonial(models.Model):
    """Client testimonial displayed on the About page ('What Our Clients Say')."""

    quote = models.TextField()
    author = models.CharField(max_length=120, default='Verified Client')
    role = models.CharField(max_length=120, blank=True, help_text="Optional label, e.g. Homeowner, Enugu")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.author}: {self.quote[:40]}"


class SiteSettings(models.Model):
    """Singleton storing editable site-wide contact details and header locations."""

    locations_text = models.CharField(
        max_length=200,
        default='Enugu · Owerri · Anambra · Asaba · Lagos',
        help_text="Locations shown in the top utility bar",
    )
    head_office_address = models.CharField(
        max_length=300,
        default='23 Liberty Estate Phase 2, by Library Bus Stop, Independence Layout, Enugu',
    )
    primary_phone = models.CharField(max_length=40, default='+234 708 360 0327')
    secondary_phone = models.CharField(max_length=40, blank=True, default='+234 809 164 7093')
    whatsapp_number = models.CharField(
        max_length=30,
        default='2348091647093',
        help_text="Digits only with country code, e.g. 2348091647093",
    )
    email = models.EmailField(default='info@vaticanprojects.com')
    inspection_hours = models.CharField(max_length=150, default='Monday – Saturday · 09:00 – 17:00 WAT')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'

    def __str__(self):
        return 'Site Contact Settings'

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class OfficeLocation(models.Model):
    """Head office and branch offices displayed on About and Contact pages."""

    name = models.CharField(max_length=120, help_text="e.g. Enugu · Head Office, Lagos, Asaba")
    label = models.CharField(max_length=60, default='Branch Office', help_text="e.g. Office, Head Office, Branch Office")
    address = models.CharField(max_length=350)
    phone = models.CharField(max_length=40)
    is_head_office = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class VigorPackage(models.Model):
    """Editable investment window cards on the VIGOR partnership page."""

    DEFAULTS = [
        (
            'developer',
            'vigor_developer',
            'Developer-to-Developer Partnership',
            'Strategic partnerships with existing property developers, real estate companies and institutional investors.',
            1,
        ),
        (
            'grassroot',
            'vigor_investor',
            'Grassroots Investment Partnership',
            'An accessible investment participation structure for individuals, employees, small business owners and other qualified investors.',
            2,
        ),
        (
            'landowner',
            'vigor_landowner',
            'Landowner Joint Venture Development',
            'Partnerships with landowners who contribute land while Vatican provides development expertise, project management, capital mobilization and marketing.',
            3,
        ),
    ]

    slug = models.SlugField(max_length=40, unique=True)
    hero_key = models.CharField(max_length=50)
    title = models.CharField(max_length=150)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title

    @classmethod
    def get_all(cls):
        existing = {p.slug: p for p in cls.objects.all()}
        for slug, hero_key, title, desc, order in cls.DEFAULTS:
            if slug not in existing:
                existing[slug] = cls.objects.create(
                    slug=slug,
                    hero_key=hero_key,
                    title=title,
                    description=desc,
                    order=order,
                )
        return sorted(existing.values(), key=lambda p: (p.order, p.id))


class PageHero(models.Model):
    """Admin-uploaded hero (banner) image for a page. Falls back to the built-in default when empty."""

    key = models.CharField(max_length=50, unique=True)
    image = models.ImageField(upload_to='heroes/', blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.key
