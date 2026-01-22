import os
import sys
from atproto import Client, models

# Get credentials from GitHub Secrets
BOT_HANDLE = os.environ.get("BOT_HANDLE")
BOT_PASSWORD = os.environ.get("BOT_PASSWORD")

def main():
    if not BOT_HANDLE or not BOT_PASSWORD:
        print("Error: Missing environment variables.")
        sys.exit(1)

    client = Client()
    client.login(BOT_HANDLE, BOT_PASSWORD)
    print(f"🤖 Bot logged in as {BOT_HANDLE}. Checking mentions...")

    try:
        # --- FIX IS HERE ---
        # We must pass 'limit' inside a 'params' dictionary
        response = client.app.bsky.notification.list_notifications(params={'limit': 25})
        notifications = response.notifications
        
        # Filter for unread mentions
        unread = [n for n in notifications if not n.is_read and n.reason == 'mention']

        if not unread:
            print("No new mentions.")
            return # Exit successfully

        for notif in unread:
            print(f"Processing mention from {notif.author.handle}...")

            # 2. Construct the Quote Post
            parent_uri = notif.uri
            parent_cid = notif.cid

            embed_record = models.AppBskyEmbedRecord.Main(
                record=models.ComAtprotoRepoStrongRef.Main(
                    cid=parent_cid,
                    uri=parent_uri
                )
            )

            # 3. Post "Confirmed!" (Change this text if you want)
            client.post(
                text="Confirmed!",
                embed=embed_record
            )
            print(f"✅ Quoted post from {notif.author.handle}")

        # 4. Mark notifications as read
        # We use the 'indexed_at' of the most recent notification to mark all as seen
        client.app.bsky.notification.update_seen(
            data={'seen_at': notifications[0].indexed_at}
        )
        print("Marked notifications as read.")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()