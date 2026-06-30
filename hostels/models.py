from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User

class Hostel(models.Model):
    GENDER_CHOICES = [
        ('Boys', 'Boys'),
        ('Girls', 'Girls'),
        ('Co-ed', 'Co-ed'),
    ]

    name = models.CharField(max_length=150)
    location = models.CharField(max_length=255)
    college = models.CharField(max_length=150, help_text="Associated college name")
    gender_type = models.CharField(max_length=10, choices=GENDER_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Price per month")
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(5.0)])
    description = models.TextField()
    is_recommended = models.BooleanField(default=False)
    
    # Details matching the grid
    available_rooms = models.IntegerField(default=1)
    room_type_detail = models.CharField(max_length=100, default="Sharing / Single")
    mess_detail = models.CharField(max_length=100, default="Included")
    notice_period = models.IntegerField(default=15, help_text="Notice period in days")
    
    # Amenities check-boxes
    wifi = models.BooleanField(default=False)
    mess = models.BooleanField(default=False)
    laundry = models.BooleanField(default=False)
    water_24_7 = models.BooleanField(default=False)
    security = models.BooleanField(default=False)
    power_backup = models.BooleanField(default=False)
    
    # Image references (saved in static/media)
    main_image = models.ImageField(upload_to='hostel_images/', blank=True, null=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='hostels')

    def __str__(self):
        return self.name

    @property
    def review_count(self):
        return self.reviews.count()

class HostelImage(models.Model):
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='hostel_images/')

    def __str__(self):
        return f"{self.hostel.name} Image {self.id}"

class Review(models.Model):
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='reviews')
    author_name = models.CharField(max_length=100)
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.author_name} for {self.hostel.name}"

class ContactRequest(models.Model):
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='leads')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Contact request for {self.hostel.name} from {self.name}"

class HostelSubmission(models.Model):
    name = models.CharField(max_length=150)
    location = models.CharField(max_length=255)
    college = models.CharField(max_length=150)
    gender_type = models.CharField(max_length=10, choices=Hostel.GENDER_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    contact_phone = models.CharField(max_length=15)
    description = models.TextField()
    
    wifi = models.BooleanField(default=False)
    mess = models.BooleanField(default=False)
    laundry = models.BooleanField(default=False)
    water_24_7 = models.BooleanField(default=False)
    security = models.BooleanField(default=False)
    power_backup = models.BooleanField(default=False)
    
    main_image = models.ImageField(upload_to='hostel_images/', blank=True, null=True)
    is_approved = models.BooleanField(default=False, help_text="Toggled by admin approval action")
    hostel = models.OneToOneField('Hostel', on_delete=models.SET_NULL, null=True, blank=True, related_name='submission')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='submissions')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        is_new_approval = False
        if self.is_approved and not self.hostel:
            is_new_approval = True
            # Create active Hostel record so it goes live instantly
            hostel = Hostel.objects.create(
                name=self.name,
                location=self.location,
                college=self.college,
                gender_type=self.gender_type,
                price=self.price,
                description=self.description,
                wifi=self.wifi,
                mess=self.mess,
                laundry=self.laundry,
                water_24_7=self.water_24_7,
                security=self.security,
                power_backup=self.power_backup,
                main_image=self.main_image,
                available_rooms=1,
                is_recommended=False,
                owner=self.owner
            )
            self.hostel = hostel
        elif self.is_approved and self.hostel:
            # Sync edits directly to the live listing
            hostel = self.hostel
            hostel.name = self.name
            hostel.location = self.location
            hostel.college = self.college
            hostel.gender_type = self.gender_type
            hostel.price = self.price
            hostel.description = self.description
            hostel.wifi = self.wifi
            hostel.mess = self.mess
            hostel.laundry = self.laundry
            hostel.water_24_7 = self.water_24_7
            hostel.security = self.security
            hostel.power_backup = self.power_backup
            hostel.main_image = self.main_image
            hostel.owner = self.owner
            hostel.save()

        super().save(*args, **kwargs)

        if is_new_approval and self.hostel:
            # Duplicate gallery images from submission to live listing
            for sub_img in self.images.all():
                HostelImage.objects.create(
                    hostel=self.hostel,
                    image=sub_img.image
                )

    def __str__(self):
        return f"Submission: {self.name} by owner (Approved: {self.is_approved})"

class HostelSubmissionImage(models.Model):
    submission = models.ForeignKey(HostelSubmission, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='hostel_images/')

    def __str__(self):
        return f"Submission {self.submission.name} Image {self.id}"
