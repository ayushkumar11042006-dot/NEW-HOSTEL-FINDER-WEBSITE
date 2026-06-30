document.addEventListener('DOMContentLoaded', () => {
    // 1. Gallery Thumbnail Toggle (Detail Page)
    const thumbnails = document.querySelectorAll('.thumbnail');
    const mainImage = document.querySelector('#main-hostel-image');

    if (thumbnails.length > 0 && mainImage) {
        thumbnails.forEach(thumb => {
            thumb.addEventListener('click', () => {
                // Remove active class from all thumbnails
                thumbnails.forEach(t => t.classList.remove('active'));
                
                // Add active class to clicked thumbnail
                thumb.classList.add('active');
                
                // Update main image source
                const newSrc = thumb.dataset.image;
                mainImage.src = newSrc;
            });
        });
    }

    // 2. Favorite Toggler (Detail & Search Pages)
    const favButtons = document.querySelectorAll('.btn-fav-toggle');
    favButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const hostelId = btn.dataset.hostelId;
            const toggleUrl = `/hostel/${hostelId}/favorite/`;

            fetch(toggleUrl, {
                method: 'GET',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(res => res.json())
            .then(data => {
                if (data.is_favorite) {
                    btn.classList.add('favorited');
                    const textSpan = btn.querySelector('.fav-text');
                    if (textSpan) textSpan.textContent = 'Saved to Favourites';
                    
                    // For grid cards icons if present
                    const icon = btn.querySelector('i');
                    if (icon) {
                        icon.classList.remove('fa-regular');
                        icon.classList.add('fa-solid');
                    }
                } else {
                    btn.classList.remove('favorited');
                    const textSpan = btn.querySelector('.fav-text');
                    if (textSpan) textSpan.textContent = 'Save to Favourite';
                    
                    // For grid cards icons if present
                    const icon = btn.querySelector('i');
                    if (icon) {
                        icon.classList.remove('fa-solid');
                        icon.classList.add('fa-regular');
                    }
                }
            })
            .catch(err => console.error('Error toggling favorite:', err));
        });
    });

    // 3. Load More Hostels (Search Page client-side pagination)
    const loadMoreBtn = document.querySelector('#btn-load-more');
    const hostelCards = document.querySelectorAll('.hostels-grid .hostel-card');
    const itemsToShow = 4;
    let currentShown = itemsToShow;

    if (hostelCards.length > 0) {
        // Initially hide items beyond 4
        hostelCards.forEach((card, index) => {
            if (index >= itemsToShow) {
                card.style.display = 'none';
            }
        });

        // Hide load more button if total cards are less than or equal to itemsToShow
        if (hostelCards.length <= itemsToShow && loadMoreBtn) {
            loadMoreBtn.style.display = 'none';
        }

        if (loadMoreBtn) {
            loadMoreBtn.addEventListener('click', () => {
                let count = 0;
                hostelCards.forEach((card, index) => {
                    if (index >= currentShown && count < itemsToShow) {
                        card.style.display = 'flex';
                        count++;
                    }
                });
                currentShown += count;

                // Hide load more button if all are shown
                if (currentShown >= hostelCards.length) {
                    loadMoreBtn.style.display = 'none';
                }
            });
        }
    }

    // 4. Contact Modal Lead Form (Detail Page)
    const openModalBtn = document.querySelector('#btn-open-contact-modal');
    const closeModalBtn = document.querySelector('#btn-close-contact-modal');
    const contactModal = document.querySelector('#contact-modal');

    if (openModalBtn && contactModal) {
        openModalBtn.addEventListener('click', () => {
            contactModal.style.display = 'flex';
        });
    }

    if (closeModalBtn && contactModal) {
        closeModalBtn.addEventListener('click', () => {
            contactModal.style.display = 'none';
        });

        // Close modal when clicking outside content
        window.addEventListener('click', (e) => {
            if (e.target === contactModal) {
                contactModal.style.display = 'none';
            }
        });
    }

    // 5. Auto Close Alert Messages
    const alertCloses = document.querySelectorAll('.alert-close');
    alertCloses.forEach(btn => {
        btn.addEventListener('click', () => {
            btn.parentElement.style.display = 'none';
        });
    });

    // 6. Profile Icon Dropdown Menu
    const profileMenuBtn = document.getElementById('profileMenuBtn');
    const profileDropdown = document.getElementById('profileDropdown');
    if (profileMenuBtn && profileDropdown) {
        profileMenuBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            const isShown = profileDropdown.style.display === 'block';
            profileDropdown.style.display = isShown ? 'none' : 'block';
        });

        document.addEventListener('click', () => {
            profileDropdown.style.display = 'none';
        });
    }
});
