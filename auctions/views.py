from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.db.models import Max
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required

from .models import User, Listings, Comments, WatchList, Bids, Category
from .forms import CommentForm, BidForm, ListingForm


def index(request):
    active_listings = Listings.objects.filter(isActive=True)
    watchlists = None
    if request.user.is_authenticated:
        watchlists = WatchList.objects.filter(user=request.user).count()


    return render(request, "auctions/index.html",
                  {
                      'active_listings': active_listings,
                      'watchlists': watchlists,
                  })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")


def detail(request, pk):
    listing = get_object_or_404(Listings, pk=pk)
    comment_form = CommentForm()
    bid_form = BidForm()
    exists = None

    if request.user.is_authenticated:
        exists = WatchList.objects.filter(user=request.user, listing=listing).exists()

    highest_bid = Bids.objects.filter(listing=listing).aggregate(Max("amount"))["amount__max"]
    existing_bids = Bids.objects.filter(listing=listing).count()

    comments = Comments.objects.filter(listing=listing.pk).all()



    if listing is None:
        return messages.error(request, "Listing not found.")

    return render(request, "auctions/detail.html", {
            "listing": listing,
            "comment_form": comment_form,
            "comments": comments,
            "bid_form": bid_form,
            "exists": exists,
            "highest_bid": highest_bid,
            "existing_bids": existing_bids,
        })

@login_required(login_url="login")
def leave_comment(request, listing_id):
    listing = get_object_or_404(Listings, pk=listing_id)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.listing = listing
            comment.author = request.user
            comment.save()
            messages.success(request, "Comment saved.")
            return redirect("details", listing_id)
    return redirect("details", listing_id)

@login_required(login_url="login")
def delete_comment(request, comment_id):
    comment = Comments.objects.get(pk=comment_id)
    Comments.objects.filter(id=comment_id).delete()
    return redirect("details", comment.listing.pk)


@login_required(login_url="login")
def create_listing(request):
    form = ListingForm()
    watchlists = WatchList.objects.filter(user=request.user).count()


    if request.method == "POST":
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            messages.success(request, "Listing created.")
            return redirect("details", listing.pk)

    return render(request, "auctions/create_listing.html", {
        "form": form,
        "watchlists": watchlists

    })


@login_required(login_url="login")
def update_listing(request, listing_id):
    listing = get_object_or_404(Listings, pk=listing_id)

    form = ListingForm(instance=listing)

    if request.method == "POST":
        form = ListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            messages.success(request, "Listing updated.")
            return redirect("details", listing.pk)
    return render(request, "auctions/update_listing.html", {
        "form": form,
        "listing": listing,
    })

@login_required(login_url="login")
def delete_listing(request, listing_id):
    Listings.objects.get(pk=listing_id).delete()
    return redirect("index")


@login_required(login_url="login")
def watch_lists(request):
    watch_lists = WatchList.objects.filter(user=request.user).all()
    watchlists = WatchList.objects.filter(user=request.user).count()

    return render(request, "auctions/watchlist.html", {
        "watch_lists": watch_lists,
        "watchlists": watchlists,
    })

@login_required(login_url='login')
def remove(request):
    if request.method == "POST":
        listing_id = request.POST.get("listing_id")
        listing = get_object_or_404(Listings, pk=request.POST.get("listing_id"))
        WatchList.objects.get(listing=listing).delete()
        return redirect("watch_lists")


@login_required(login_url='login')
def add_watchlist(request):
    if request.method == 'POST':
        listing_id = request.POST.get('listing_id')
        listing = get_object_or_404(Listings, pk=listing_id)


        if listing is None:
            messages.error(request, "Listing not found.")
            return redirect("details", listing_id)

        new = WatchList.objects.update_or_create(listing=listing, user=request.user)
        return redirect("details", listing_id)


@login_required(login_url='login')
def bid(request, listing_id):
    listing = get_object_or_404(Listings, pk=listing_id)

    if request.method == "POST":
        highest_bid = Bids.objects.filter(listing=listing).aggregate(Max("amount"))["amount__max"]
        existing_bids = Bids.objects.filter(listing=listing).count()
        form = BidForm(request.POST)
        if form.is_valid():
            new = int(form.cleaned_data['amount'])
            if existing_bids <= 0:
                if new < listing.starting_bid:
                    messages.error(request, "Bid must be greater than starting bid.")
                    return redirect("details", listing.pk)

            if highest_bid is not None:

                if new < listing.starting_bid:
                    messages.error(request, "Bid must be greater than starting bid.")
                    return redirect("details", listing.pk)

                if new <= highest_bid:
                    messages.error(request, f"The highest bid is {highest_bid}. Your bid must be greater")
                    return redirect("details", listing.pk)



            biddes = form.save(commit=False)
            biddes.listing = listing
            biddes.buyer = request.user
            biddes.save()
            messages.success(request, "Bid created.")
            return redirect("details", listing.pk)



@login_required(login_url='login')
def closed_listing(request):
    closed_listing = Listings.objects.filter(isActive=False)
    watchlists = WatchList.objects.filter(user=request.user).count()


    return render(request, "auctions/closed_listing.html", {
       "closed_listing": closed_listing,
        "watchlists": watchlists
    })

def close_listing(request):

    if request.method == "POST":
        listing_id = request.POST.get("listing_id")
        listing = get_object_or_404(Listings, pk=listing_id)
        highest_bid = Bids.objects.filter(listing=listing).aggregate(Max("amount"))["amount__max"]
        winner = Bids.objects.filter(amount=highest_bid).first()
        watchlists = WatchList.objects.filter(user=request.user).count()

        if listing is None:
            messages.error(request, "Listing not found.")
            return redirect("details", listing_id)

        # close the listing
        listing.isActive = False
        listing.save()

        return render(request, "auctions/detail.html", {
            "winner": winner,
            "listing": listing,
            "watchlists": watchlists
        })

def winner(request, listing_id):
    listing = get_object_or_404(Listings, pk=listing_id)
    comment_form = CommentForm()
    comments = Comments.objects.filter(listing=listing).all()

    highest_bid = Bids.objects.filter(listing=listing).aggregate(Max("amount"))["amount__max"]
    winner = Bids.objects.filter(amount=highest_bid).first()

    if listing is None:
        messages.error(request, "Listing not found.")
        return redirect("details", listing_id)

    return render(request, "auctions/winner.html", {
        "winner": winner,
        "listing": listing,
        "comment_form": comment_form,
        "comments": comments
    })



def category_search(request):
    categories = Category.objects.all()

    return render(request, "auctions/category.html", {
        "categories": categories,
    })

def filter_category(request, category_id):
    category = Category.objects.get(pk=category_id)
    items = Listings.objects.filter(category=category, isActive=True).count()
    listings = Listings.objects.filter(category_id=category_id, isActive=True)
    watchlists = WatchList.objects.filter(user=request.user).count()

    return render(request, "auctions/filter_category.html", {
        "active_listings": listings,
        "category": category,
        "items": items,
        "watchlists": watchlists
    })