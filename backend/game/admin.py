from django.contrib import admin

from .models import Guess, Player, Room, Round

admin.site.register(Room)
admin.site.register(Player)
admin.site.register(Round)
admin.site.register(Guess)
