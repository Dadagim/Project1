from django.contrib.auth.models import AbstractUser
from django.db import models
from pydantic import ValidationError


class User(AbstractUser):
    pass

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Listings(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='listings', null=True)
    title = models.CharField(max_length=100)
    description = models.TextField()
    starting_bid = models.PositiveIntegerField()
    image = models.ImageField(upload_to='images/', null=True, blank=True)
    isActive = models.BooleanField(default=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.starting_bid}) created by {self.owner}'


class Comments(models.Model):
    listing = models.ForeignKey(Listings, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.listing} | ({self.content}) created by {self.author}'


class Bids(models.Model):
    listing = models.ForeignKey(Listings, on_delete=models.CASCADE, related_name='bids')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bids')
    amount = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def total(self):
        return (self.amount * self.buyer.starting_bid)

    @property
    def validate_bids(self):
        if self.amount < 0 or self.amount < self.listing.sarting_bid:
            raise ValidationError('Bid amount must be greater than 0')
        else:
            return True

    def maximum_bid(self):
        return self.amount.max()

    def __str__(self):
        return f'{self.listing} | ({self.amount}) created by {self.buyer}'

class WatchList(models.Model):
    listing = models.ForeignKey(Listings, on_delete=models.CASCADE, related_name='watchlists')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watchlists')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("listing", "user")

    def __str__(self):
        return f'{self.listing} | {self.user}'

