from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def conversation_list(request):

    conversations = request.user.conversations.all().order_by(
        "-created_at"
    )
    return render(
        request,
        "messaging/conversation_list.html",
        {"conversations": conversations}
    )
# Create your views here.
