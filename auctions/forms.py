from django import forms
from .models import *

STYLE = "width:99%; height:40px; padding: 10px; border: 1px solid gray; border-radius: 5px; outline: none"
AREA = "width:100%;padding: 10px "

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comments
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={"class": "form-control",
                                                 "placeholder": "Leave a comment.",
                                                 }),
        }



class BidForm(forms.ModelForm):
    class Meta:
        model = Bids
        fields = ["amount"]


class ListingForm(forms.ModelForm):

    class Meta:
        model = Listings
        fields = ["category" ,"title", "description", "starting_bid", "image"]
        widgets = {
            "category": forms.Select(attrs={"class": "form-control",
                                            "placeholder": "Select Category",
                                            "style": STYLE,}),
            "title": forms.TextInput(attrs={"class": "form-control",
                                         "placeholder": "Eg. Chair ",
                                         "style": STYLE,
                                         }),
            "description": forms.Textarea(attrs={"class": "form-control",
                                                 "placeholder": "Describe your Product",
                                                 "style":AREA,
                                                 }),
            "starting_bid": forms.NumberInput(attrs={"class": "form-control",
                                                     "style": STYLE,
                                                     "placeholder": "Enter your Bid",}),
            "image": forms.FileInput(attrs={"class": "form-control",
                                            "style": STYLE,})

        }
