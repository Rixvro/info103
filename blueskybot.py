import os
from atproto import Client
from dotenv import load_dotenv
from IPython.display import HTML, Image, display
import nltk
import html
from nltk.sentiment import SentimentIntensityAnalyzer
import re #load a "regular expression" library for helping to parse text
from atproto import IdResolver # Load the atproto IdResolver library to get offical ATProto user IDs
from pathlib import Path

nltk.download(["vader_lexicon"])
sia = SentimentIntensityAnalyzer()

load_dotenv()

handle=os.getenv("handle")
password=os.getenv("password")

# Login to Bluesky
# TODO: Put your bluesky account info in the bluesky_keys.py file

client = Client(base_url="https://bsky.social")
client.login(handle, password)

def display_indented(text, left_margin=0, color="white"):
    display(
        HTML(
            "<pre style='border:solid 1px;padding:3px;margin-top:3px;margin-bottom:3px;margin-left:"+ str(left_margin) + "px;background-color:"+color+"'>" + 
            html.escape(text) + 
            "</pre>"
        )
    )


def get_at_post_link_from_url(url):
    # Initialize and log in with the client

    # Extract username and post ID from the URL
    match = re.search(r'https://bsky.app/profile/([^/]+)/post/([^/]+)', url)
    if not match:
        raise ValueError("Invalid Bluesky post URL format.")
    user_handle, post_id = match.groups()

    # Construct the at:// URI
    post_uri = f"at://{user_handle}/app.bsky.feed.post/{post_id}"

    return post_uri


def get_author_profle_from_post(post):
    author_did = post.author.did
    author_profile = client.app.bsky.actor.get_profile({'actor': author_did})
    return author_profile

# function to convert a feed from a weblink url to the special atproto "at" URI
def get_at_feed_link_from_url(url):
    
    # Get the user did and feed id from the weblink url
    match = re.search(r'https://bsky.app/profile/([^/]+)/feed/([^/]+)', url)
    if not match:
        raise ValueError("Invalid Bluesky feed URL format.")
    user_handle, feed_id = match.groups()

    # Get the official atproto user ID (did) from the handle
    resolver = IdResolver()
    did = resolver.handle.resolve(user_handle)
    if not did:
        raise ValueError(f'Could not resolve DID for handle "{user_handle}".')

    # Construct the at:// URI
    post_uri = f"at://{did}/app.bsky.feed.generator/{feed_id}"


def print_post_thread(postUrl, show_hidden=False):

    at_post_link = get_at_post_link_from_url(postUrl)
    
    # Fetch the post details
    post_data = client.get_post_thread(at_post_link)
    
    print_post_and_replies(post_data.thread, show_hidden=show_hidden)


with open("dog.jpg", "rb") as f:
    image_data = f.read()

upload = client.upload_blob(image_data)

def print_post_and_replies(postInfo, num_indents=0, show_hidden=False):
    
    # make sure this post isn't blocked (since we can't read blocked posts)
    if not (hasattr(postInfo,'blocked') and postInfo.blocked):
        
        post = postInfo.post
        replies = postInfo.replies

        # If replies is None, make it an empty array (so the for loop later doesn't crash)
        if not replies:
            replies = []
    
        display_text = (
            post.record.text + "\n" +
            "-- " + str(post.author.display_name) + " (" + str(post.author.handle) + ")\n" + 
            " (likes: " + str(post.like_count) + 
            ", replies: " + str(post.reply_count) +
            ", reposts: " + str(post.repost_count) +
            ", quotes: " + str(post.quote_count) +
            ") - " 
        )

        if should_display(post):
            display_indented(display_text, num_indents*20)
            client.send_post(
                text="Stay positive!",
                embed={
                    "$type": "app.bsky.embed.images",
                    "images": [
                        {
                            "alt": "A dog",
                            "image": upload.blob
                        }
                    ]
                },
                reply_to={'root': {'uri': post.uri, 'cid': post.cid}, 
                          'parent': {'uri': post.uri, 'cid': post.cid}}
            )
            
        elif(show_hidden):
            display_indented(display_text, num_indents*20, color='LightCoral')


def should_display(post):
    # Copied over function now being repurposed
    # Used to check if we're a t a low enough sentimental value to reply
    if (sia.polarity_scores(post.record.text)["compound"] <= 0):
        return True

    return False

print_post_thread("https://bsky.app/profile/info103-jack.bsky.social/post/3n3sarlkgqc2j", False)
client.client.send_post(
                text="Daily message: STAY POSITIVE!",
                embed={
                    "$type": "app.bsky.embed.images",
                    "images": [
                        {
                            "alt": "A dog",
                            "image": upload.blob
                        }
                    ]
                },
                reply_to={'root': {'uri': post.uri, 'cid': post.cid}, 
                     
