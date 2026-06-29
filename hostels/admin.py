from django.contrib import admin
from .models import Hostel, HostelImage, Review, ContactRequest, HostelSubmission, HostelSubmissionImage

class HostelImageInline(admin.TabularInline):
    model = HostelImage
    extra = 1

class HostelSubmissionImageInline(admin.TabularInline):
    model = HostelSubmissionImage
    extra = 1

@admin.register(Hostel)
class HostelAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'college', 'gender_type', 'price', 'rating', 'is_recommended')
    list_filter = ('gender_type', 'is_recommended', 'college')
    search_fields = ('name', 'location', 'college')
    inlines = [HostelImageInline]

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'hostel', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('author_name', 'comment', 'hostel__name')

@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'hostel', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email', 'phone', 'hostel__name')

@admin.register(HostelSubmission)
class HostelSubmissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'college', 'gender_type', 'price', 'contact_phone', 'is_approved', 'created_at')
    list_filter = ('gender_type', 'is_approved', 'created_at')
    search_fields = ('name', 'location', 'college', 'contact_phone')
    inlines = [HostelSubmissionImageInline]
    actions = ['approve_submissions']

    @admin.action(description="Approve selected submissions and publish them live")
    def approve_submissions(self, request, queryset):
        count = 0
        for submission in queryset:
            if not submission.is_approved:
                submission.is_approved = True
                submission.save()
                count += 1
                
        self.message_user(request, f"Successfully approved and published {count} hostels.")

