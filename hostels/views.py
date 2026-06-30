from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q, Avg
from django.views.decorators.http import require_POST
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Hostel, HostelImage, Review, ContactRequest, HostelSubmission, HostelSubmissionImage

def get_all_colleges():
    raw_colleges = Hostel.objects.values_list('college', flat=True).distinct()
    college_set = set()
    for rc in raw_colleges:
        if rc:
            parts = [p.strip() for p in rc.split('/')]
            college_set.update(parts)
    return sorted(list(college_set))

def home(request):
    # Fetch distinct colleges for search auto-complete/selection
    colleges = get_all_colleges()
    return render(request, 'hostels/home.html', {
        'colleges': colleges,
    })

def search_hostels(request):
    query = request.GET.get('q', '')
    college_filter = request.GET.get('college', '')
    gender_filter = request.GET.get('gender', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    sort_by = request.GET.get('sort_by', '')

    hostels = Hostel.objects.all()

    # Search query (by name or location)
    if query:
        hostels = hostels.filter(Q(name__icontains=query) | Q(location__icontains=query) | Q(college__icontains=query))

    # College filter (matches individual colleges separated by '/')
    if college_filter:
        hostels = hostels.filter(college__icontains=college_filter)

    # Gender filter
    if gender_filter:
        hostels = hostels.filter(gender_type=gender_filter)

    # Price range filters
    if min_price:
        try:
            hostels = hostels.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            hostels = hostels.filter(price__lte=float(max_price))
        except ValueError:
            pass

    # Sort
    if sort_by == 'price_asc':
        hostels = hostels.order_by('price')
    elif sort_by == 'price_desc':
        hostels = hostels.order_by('-price')
    elif sort_by == 'rating_desc':
        hostels = hostels.order_by('-rating')
    else:
        # Default sorting: recommended first, then rating
        hostels = hostels.order_by('-is_recommended', '-rating')

    # Get recommended hostel (we display one prominent recommended hostel)
    recommended_hostel = hostels.filter(is_recommended=True).first()
    
    # All hostels for the grid (excluding the recommended one shown at the top, if present in list)
    if recommended_hostel:
        all_hostels_list = hostels.exclude(id=recommended_hostel.id)
    else:
        all_hostels_list = hostels

    # Colleges list for dropdown
    colleges = get_all_colleges()
    
    # Get user favorites from session
    favorites = request.session.get('favorites', [])

    return render(request, 'hostels/search.html', {
        'recommended_hostel': recommended_hostel,
        'hostels': all_hostels_list,
        'colleges': colleges,
        'favorites': favorites,
        'query': query,
        'college_filter': college_filter,
        'gender_filter': gender_filter,
        'min_price': min_price,
        'max_price': max_price,
        'sort_by': sort_by,
    })

def hostel_detail(request, pk):
    hostel = get_object_or_404(Hostel, pk=pk)
    images = hostel.images.all()
    reviews = hostel.reviews.all().order_by('-created_at')
    
    # Other Hostels You May Like (similar price/location/gender, excluding current)
    similar_hostels = Hostel.objects.filter(gender_type=hostel.gender_type).exclude(id=hostel.id)[:4]
    if not similar_hostels.exists():
        similar_hostels = Hostel.objects.exclude(id=hostel.id)[:4]
        
    favorites = request.session.get('favorites', [])
    is_favorite = hostel.id in favorites

    return render(request, 'hostels/detail.html', {
        'hostel': hostel,
        'images': images,
        'reviews': reviews,
        'similar_hostels': similar_hostels,
        'is_favorite': is_favorite,
    })

@require_POST
def submit_review(request, pk):
    hostel = get_object_or_404(Hostel, pk=pk)
    author_name = request.POST.get('author_name', 'Anonymous')
    rating = request.POST.get('rating')
    comment = request.POST.get('comment', '')

    if not rating:
        messages.error(request, "Please provide a rating.")
        return redirect('hostels:detail', pk=hostel.id)

    try:
        rating_val = int(rating)
        if 1 <= rating_val <= 5:
            Review.objects.create(
                hostel=hostel,
                author_name=author_name,
                rating=rating_val,
                comment=comment
            )
            
            # Recalculate average rating
            avg_rating = hostel.reviews.aggregate(Avg('rating'))['rating__avg']
            hostel.rating = avg_rating if avg_rating is not None else 0.0
            hostel.save()
            messages.success(request, "Review submitted successfully!")
        else:
            messages.error(request, "Rating must be between 1 and 5.")
    except ValueError:
        messages.error(request, "Invalid rating value.")

    return redirect('hostels:detail', pk=hostel.id)

@require_POST
def contact_hostel(request, pk):
    hostel = get_object_or_404(Hostel, pk=pk)
    name = request.POST.get('name')
    email = request.POST.get('email')
    phone = request.POST.get('phone')
    message = request.POST.get('message', '')

    if name and email and phone:
        ContactRequest.objects.create(
            hostel=hostel,
            name=name,
            email=email,
            phone=phone,
            message=message
        )
        messages.success(request, "Your contact request has been sent! The hostel owner will get in touch with you shortly.")
    else:
        messages.error(request, "Please fill in all required fields (Name, Email, and Phone).")

    return redirect('hostels:detail', pk=hostel.id)

def toggle_favorite(request, pk):
    hostel = get_object_or_404(Hostel, pk=pk)
    favorites = request.session.get('favorites', [])
    
    if hostel.id in favorites:
        favorites.remove(hostel.id)
        is_favorite = False
    else:
        favorites.append(hostel.id)
        is_favorite = True
        
    request.session['favorites'] = favorites
    request.session.modified = True
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'is_favorite': is_favorite})
        
    return redirect(request.META.get('HTTP_REFERER', 'hostels:detail'))

@login_required
def list_hostel(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        location = request.POST.get('location')
        college = request.POST.get('college')
        gender_type = request.POST.get('gender_type')
        price = request.POST.get('price')
        contact_phone = request.POST.get('contact_phone')
        description = request.POST.get('description')
        
        wifi = request.POST.get('wifi') == 'on'
        mess = request.POST.get('mess') == 'on'
        laundry = request.POST.get('laundry') == 'on'
        water_24_7 = request.POST.get('water_24_7') == 'on'
        security = request.POST.get('security') == 'on'
        power_backup = request.POST.get('power_backup') == 'on'
        
        main_image = request.FILES.get('main_image')

        if name and location and college and price and contact_phone:
            # Save submission log entry linked to owner
            submission = HostelSubmission.objects.create(
                name=name,
                location=location,
                college=college,
                gender_type=gender_type,
                price=price,
                contact_phone=contact_phone,
                description=description,
                wifi=wifi,
                mess=mess,
                laundry=laundry,
                water_24_7=water_24_7,
                security=security,
                power_backup=power_backup,
                main_image=main_image,
                owner=request.user,
                is_approved=False
            )
            
            # Save multiple gallery images
            gallery_images = request.FILES.getlist('gallery_images')
            for g_img in gallery_images:
                HostelSubmissionImage.objects.create(
                    submission=submission,
                    image=g_img
                )
                
            messages.success(request, f"Hostel '{name}' submitted successfully! It will be reviewed by the admin and listed once approved.")
            return redirect('hostels:home')
        else:
            messages.error(request, "Please fill in all required fields.")
            
    return render(request, 'hostels/list_hostel.html')

def login_register_view(request):
    if request.user.is_authenticated:
        return redirect('hostels:home')
        
    next_url = request.GET.get('next', request.POST.get('next', ''))
    active_tab = 'login'

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'login':
            active_tab = 'login'
            username_input = request.POST.get('username', '').strip()
            password_input = request.POST.get('password', '')
            
            if not username_input or not password_input:
                messages.error(request, "Please fill in all fields.")
            else:
                # Support email or username login
                username = username_input
                if '@' in username_input:
                    try:
                        user_obj = User.objects.get(email=username_input)
                        username = user_obj.username
                    except User.DoesNotExist:
                        pass
                
                user = authenticate(request, username=username, password=password_input)
                if user is not None:
                    auth_login(request, user)
                    messages.success(request, f"Welcome back, {user.username}!")
                    if next_url:
                        return redirect(next_url)
                    return redirect('hostels:home')
                else:
                    messages.error(request, "Invalid username/email or password.")
                    
        elif action == 'signup':
            active_tab = 'signup'
            username_input = request.POST.get('username', '').strip()
            email_input = request.POST.get('email', '').strip()
            password_input = request.POST.get('password', '')
            confirm_password = request.POST.get('confirm_password', '')
            
            if not username_input or not email_input or not password_input:
                messages.error(request, "Please fill in all required fields.")
            elif password_input != confirm_password:
                messages.error(request, "Passwords do not match.")
            elif User.objects.filter(username=username_input).exists():
                messages.error(request, "Username is already taken.")
            elif User.objects.filter(email=email_input).exists():
                messages.error(request, "Email is already registered.")
            else:
                user = User.objects.create_user(
                    username=username_input,
                    email=email_input,
                    password=password_input
                )
                auth_login(request, user)
                messages.success(request, f"Account created successfully! Welcome, {user.username}!")
                if next_url:
                    return redirect(next_url)
                return redirect('hostels:list_hostel')

    return render(request, 'hostels/login_register.html', {
        'next': next_url,
        'active_tab': active_tab,
    })

def logout_view(request):
    auth_logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect('hostels:home')

@login_required
def my_listings_view(request):
    # Fetch all submissions by this owner
    submissions = HostelSubmission.objects.filter(owner=request.user).order_by('-created_at')
    return render(request, 'hostels/my_listings.html', {
        'submissions': submissions
    })

@login_required
def edit_listing_view(request, pk):
    # Retrieve the submission belonging to this owner only
    submission = get_object_or_404(HostelSubmission, pk=pk, owner=request.user)
    
    if request.method == 'POST':
        # Retrieve form data
        submission.name = request.POST.get('name')
        submission.location = request.POST.get('location')
        submission.college = request.POST.get('college')
        submission.gender_type = request.POST.get('gender_type')
        submission.price = request.POST.get('price')
        submission.contact_phone = request.POST.get('contact_phone')
        submission.description = request.POST.get('description')
        
        submission.wifi = request.POST.get('wifi') == 'on'
        submission.mess = request.POST.get('mess') == 'on'
        submission.laundry = request.POST.get('laundry') == 'on'
        submission.water_24_7 = request.POST.get('water_24_7') == 'on'
        submission.security = request.POST.get('security') == 'on'
        submission.power_backup = request.POST.get('power_backup') == 'on'
        
        # Check if new cover image is uploaded
        new_main_image = request.FILES.get('main_image')
        if new_main_image:
            submission.main_image = new_main_image
            
        submission.save() # This save() will auto-propagate to live Hostel if already approved!
        
        # Process any new gallery images uploaded on edit
        new_gallery_images = request.FILES.getlist('gallery_images')
        for g_img in new_gallery_images:
            sub_img = HostelSubmissionImage.objects.create(
                submission=submission,
                image=g_img
            )
            # If already approved, also create the live HostelImage!
            if submission.is_approved and submission.hostel:
                HostelImage.objects.create(
                    hostel=submission.hostel,
                    image=sub_img.image
                )
                
        messages.success(request, f"Listing '{submission.name}' has been updated successfully!")
        return redirect('hostels:my_listings')

    return render(request, 'hostels/edit_listing.html', {
        'submission': submission,
        'gender_choices': Hostel.GENDER_CHOICES,
    })
