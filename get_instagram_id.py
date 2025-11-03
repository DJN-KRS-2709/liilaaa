import requests

# Your new access token
access_token = "EAAL5jFBYV6gBP3mqmWSsXggOVPPi7syfHSNMetXAgQ0O9LdvLlyANZBLEo5wRerVZBNDdXw08rTJBHOnHNOIAOAMI5WFybRZCv9xoIsPirbKHv48cnHid0s7RZCnQZBiN8I1ZBVNg3plXGtU0jjG6pmZAiupe3ZA4YEpuGElNzP8vlSY82ytgMPiVyDqhUwjLz1JMrL99IyNRKAI6Ll0dW6mZCIzTHXLLjmmUPoBNG8pvLoTJGfsIybPwUimKmZA2t7AZDZD"

print("🔍 Fetching your Instagram Business Account ID...\n")

# Step 1: Get Facebook Pages
url = f"https://graph.facebook.com/v18.0/me/accounts?access_token={access_token}"
response = requests.get(url)
data = response.json()

print(f"Response: {data}\n")

if 'error' in data:
    print(f"❌ Error: {data['error']['message']}")
    exit(1)

if 'data' not in data or len(data['data']) == 0:
    print("❌ No Facebook Pages found!")
    print("Make sure your Instagram account is connected to a Facebook Page.")
    exit(1)

print("📄 Found Facebook Pages:")
for page in data['data']:
    print(f"   - {page['name']} (ID: {page['id']})")

# Step 2: Get Instagram Business Account for each page
instagram_accounts = []
for page in data['data']:
    page_id = page['id']
    page_name = page['name']
    
    ig_url = f"https://graph.facebook.com/v18.0/{page_id}?fields=instagram_business_account&access_token={access_token}"
    ig_response = requests.get(ig_url)
    ig_data = ig_response.json()
    
    print(f"   Instagram check for {page_name}: {ig_data}")
    
    if 'instagram_business_account' in ig_data:
        ig_account_id = ig_data['instagram_business_account']['id']
        instagram_accounts.append({
            'page_name': page_name,
            'page_id': page_id,
            'instagram_id': ig_account_id
        })

if not instagram_accounts:
    print("\n❌ No Instagram Business Account found!")
    print("Make sure:")
    print("  1. Your Instagram account is a Business/Creator account")
    print("  2. It's connected to a Facebook Page")
    exit(1)

print("\n📸 Found Instagram Business Account(s):")
for account in instagram_accounts:
    print(f"\n   Facebook Page: {account['page_name']}")
    print(f"   Instagram Business ID: {account['instagram_id']}")
    
    # Get Instagram username
    profile_url = f"https://graph.facebook.com/v18.0/{account['instagram_id']}?fields=username,name,followers_count,media_count&access_token={access_token}"
    profile_response = requests.get(profile_url)
    profile_data = profile_response.json()
    
    if 'username' in profile_data:
        print(f"   Username: @{profile_data['username']}")
        print(f"   Name: {profile_data.get('name', 'N/A')}")
        print(f"   Followers: {profile_data.get('followers_count', 'N/A')}")
        print(f"   Posts: {profile_data.get('media_count', 'N/A')}")

print("\n" + "="*60)
print("\n✅ Configuration ready!")
if instagram_accounts:
    print(f"\nYour Instagram Business Account ID: {instagram_accounts[0]['instagram_id']}")
    print(f"Your Access Token: {access_token[:50]}...")
