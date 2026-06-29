import os
import sys
import django
from django.core.management import call_command

def main():
    print("Setting up Django environment...")
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hostelfinder_project.settings')
    django.setup()

    from hostels.models import Hostel, HostelImage, Review
    from django.contrib.auth.models import User

    # 1. Run migrations
    print("Running database migrations...")
    call_command('makemigrations', 'hostels')
    call_command('migrate')

    # 2. Create superuser
    print("Creating admin superuser...")
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Superuser created successfully (username: admin, password: admin123)")
    else:
        print("Superuser admin already exists.")

    # 3. Seed Hostels
    print("Seeding database with sample hostels...")
    
    # Delete existing data to prevent duplicates on re-run
    Review.objects.all().delete()
    HostelImage.objects.all().delete()
    Hostel.objects.all().delete()

    # Create Green Valley Hostel (Recommended)
    gv = Hostel.objects.create(
        name="Green Valley Hostel",
        location="Civil Lines, Prayagraj",
        college="MNNIT Allahabad",
        gender_type="Boys",
        price=6500.00,
        rating=4.6,
        description="Green Valley Hostel offers comfortable and affordable accommodation with modern amenities for students. Located in the heart of Civil Lines with easy connectivity to all major colleges.",
        is_recommended=True,
        available_rooms=23,
        room_type_detail="Sharing / Single",
        mess_detail="Included",
        notice_period=15,
        wifi=True,
        mess=True,
        laundry=True,
        water_24_7=True,
        security=True,
        power_backup=True,
        main_image="hostel_images/green_valley.jpg"
    )
    print("- Created Green Valley Hostel")

    # Create gallery images for Green Valley Hostel
    HostelImage.objects.create(hostel=gv, image="hostel_images/gv_gallery_1.jpg")
    HostelImage.objects.create(hostel=gv, image="hostel_images/gv_gallery_2.jpg")
    HostelImage.objects.create(hostel=gv, image="hostel_images/gv_gallery_3.jpg")
    print("- Added gallery images for Green Valley Hostel")

    # Add reviews for Green Valley Hostel
    Review.objects.create(
        hostel=gv,
        author_name="Aman Kumar",
        rating=5,
        comment="Great hostel! Clean rooms, good food and cooperative staff."
    )
    Review.objects.create(
        hostel=gv,
        author_name="Rohit Singh",
        rating=5,
        comment="Very good environment for study. Highly recommended."
    )
    print("- Added reviews for Green Valley Hostel")

    # Create Sunrise Boys Hostel
    sunrise = Hostel.objects.create(
        name="Sunrise Boys Hostel",
        location="Mumfordganj, Prayagraj",
        college="MNNIT Allahabad",
        gender_type="Boys",
        price=5500.00,
        rating=4.2,
        description="Sunrise Boys Hostel is a well-furnished accommodation option catering to boys with healthy meals, high speed internet, and regular cleaning services.",
        is_recommended=False,
        available_rooms=5,
        room_type_detail="Double Sharing",
        mess_detail="Included",
        notice_period=30,
        wifi=True,
        mess=True,
        laundry=True,
        water_24_7=True,
        security=False,
        power_backup=False,
        main_image="hostel_images/sunrise_boys.jpg"
    )
    Review.objects.create(
        hostel=sunrise,
        author_name="Vijay Yadav",
        rating=4,
        comment="Good value for money. Rooms are decent."
    )
    print("- Created Sunrise Boys Hostel")

    # Create Shivam Girls Hostel
    shivam = Hostel.objects.create(
        name="Shivam Girls Hostel",
        location="Civil Lines, Prayagraj",
        college="Allahabad University",
        gender_type="Girls",
        price=6000.00,
        rating=4.5,
        description="Shivam Girls Hostel provides a highly secure and homely living space for female students, featuring quality food and full power backup services.",
        is_recommended=False,
        available_rooms=10,
        room_type_detail="Single / Double",
        mess_detail="Included",
        notice_period=15,
        wifi=True,
        mess=True,
        laundry=False,
        water_24_7=True,
        security=True,
        power_backup=True,
        main_image="hostel_images/shivam_girls.jpg"
    )
    Review.objects.create(
        hostel=shivam,
        author_name="Priya Mishra",
        rating=5,
        comment="Very safe and clean PG for girls. The food is hygienic."
    )
    print("- Created Shivam Girls Hostel")

    # Create Student Stay Hostel
    student_stay = Hostel.objects.create(
        name="Student Stay Hostel",
        location="Naini, Prayagraj",
        college="SHUATS",
        gender_type="Co-ed",
        price=4800.00,
        rating=4.1,
        description="Student Stay Hostel is an affordable, friendly community living setup for college pupils. Close to transport networks.",
        is_recommended=False,
        available_rooms=8,
        room_type_detail="Triple Sharing",
        mess_detail="Not Included",
        notice_period=15,
        wifi=True,
        mess=False,
        laundry=False,
        water_24_7=True,
        security=True,
        power_backup=False,
        main_image="hostel_images/student_stay.jpg"
    )
    Review.objects.create(
        hostel=student_stay,
        author_name="Amit Patel",
        rating=4,
        comment="Nice budget PG. Close to college."
    )
    print("- Created Student Stay Hostel")

    # Create Peaceful PG
    peaceful = Hostel.objects.create(
        name="Peaceful PG",
        location="Ashok Nagar, Prayagraj",
        college="Allahabad University",
        gender_type="Girls",
        price=5200.00,
        rating=4.3,
        description="Peaceful PG lives up to its name, offering a quiet, clean, study-friendly environment for girls. Located in Ashok Nagar.",
        is_recommended=False,
        available_rooms=3,
        room_type_detail="Double Sharing",
        mess_detail="Included",
        notice_period=15,
        wifi=True,
        mess=True,
        laundry=False,
        water_24_7=True,
        security=False,
        power_backup=False,
        main_image="hostel_images/peaceful_pg.jpg"
    )
    Review.objects.create(
        hostel=peaceful,
        author_name="Riya Sen",
        rating=4,
        comment="Quiet place, perfect for studying. Clean bathrooms."
    )
    print("- Created Peaceful PG")

    print("\nDatabase seeding completed successfully!")

if __name__ == '__main__':
    main()
