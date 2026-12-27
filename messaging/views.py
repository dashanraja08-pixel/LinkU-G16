from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Conversation, Message


@login_required
def conversation_list(request):

    conversations = (
        Conversation.objects
        .filter(participants=request.user)
        .prefetch_related(
            "participants",
            "messages"
        )
        .order_by("-created_at")
        .distinct()
    )

    for conversation in conversations:
        conversation.other_participants = [
            user for user in conversation.participants.all()
            if user.pk != request.user.pk
        ]

        conversation.latest_message = (
            conversation.messages.order_by("-timestamp").first()
        )

    return render(
        request,
        "messaging/conversation_list.html",
        {"conversations": conversations}
    )




@login_required
def conversation_detail(request, conversation_id):

    # Get the selected conversation
    conversation = get_object_or_404(
        Conversation,
        id=conversation_id,
        participants=request.user
    )

      # Mark incoming messages as read
    conversation.messages.filter(
        is_read=False
    ).exclude(
        sender=request.user
    ).update(
        is_read=True
    )

    # Get all messages in the selected conversation
    messages = conversation.messages.select_related(
        "sender"
    ).order_by("timestamp")
    

    # Get all conversations belonging to the logged-in user
    conversations = (
        Conversation.objects
        .filter(participants=request.user)
        .prefetch_related(
            "participants",
            "messages"
        )
        .order_by("-created_at")
        .distinct()
    )

    # Identify the other participants and latest message
    for chat in conversations:

        chat.other_participants = [
            user for user in chat.participants.all()
            if user.pk != request.user.pk
        ]

        chat.latest_message = (
            chat.messages.order_by("-timestamp").first()
        )

    return render(
        request,
        "messaging/conversation_detail.html",
        {
            "conversation": conversation,
            "messages": messages,
            "conversations": conversations
        }
    )

