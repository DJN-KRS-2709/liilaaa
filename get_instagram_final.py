import requests

access_token = "EAAL5jFBYV6gBP47jzXbAP5xLdbiWapHNQtRMnGJGXr8jZAnyIEHi1H1UoHjEhHrQHfiZCN9vBKI2KiuGZB8khVmQWSkM5heFONk2ssqlzCjoIjZAhYj3zhb2s4RTIvERW9kBzvpO1UfEtSplAVlsU2ZA1fpGw0ZBUBHaIGLHPfs9aZBNSZBse4pB2vIpLZCFTZCTsTUs3XWBnLJBLqNLDRDZBqwUemFv272SPlM1ltU33oIT7e8a9Ig1hYS0DbqUKdtUwZDZD"
business_id = "3111121135721419"
page_id = "539473412590615"

print("🔍 Fetching Instagram Business Account...\n")

# Try method 1: Through business
url1 = f"https://graph.facebook.com/v18.0/{business_id}/owned_instagram_accounts?access_token={access_token}"
response1 = requests.get(url1)
data1 = response1.json()
print(f"Method 1 (Business): {data1}\n")

# Try method 2: Through page
url2 = f"https://graph.facebook.com/v18.0/{page_id}?fields=instagram_business_account&access_token={access_token}"
response2 = requests.get(url2)
data2 = response2.json()
print(f"Method 2 (Page): {data2}\n")

# Try method 3: Get pages first
url3 = f"https://graph.facebook.com/v18.0/me/accounts?access_token={access_token}"
response3 = requests.get(url3)
data3 = response3.json()
print(f"Method 3 (Pages): {data3}\n")

if 'instagram_business_account' in data2:
    ig_id = data2['instagram_business_account']['id']
    print(f"✅ Found Instagram Business Account ID: {ig_id}")
    
    # Get profile info
    url4 = f"https://graph.facebook.com/v18.0/{ig_id}?fields=username,name,biography,followers_count,follows_count,media_count,profile_picture_url&access_token={access_token}"
    response4 = requests.get(url4)
    data4 = response4.json()
    
    print(f"\n📸 Instagram Profile:")
    print(f"   Username: @{data4.get('username', 'N/A')}")
    print(f"   Name: {data4.get('name', 'N/A')}")
    print(f"   Bio: {data4.get('biography', 'N/A')}")
    print(f"   Followers: {data4.get('followers_count', 'N/A')}")
    print(f"   Following: {data4.get('follows_count', 'N/A')}")
    print(f"   Posts: {data4.get('media_count', 'N/A')}")
    
    print(f"\n{'='*60}")
    print(f"\n✅ READY TO CONFIGURE!")
    print(f"\nInstagram Account ID: {ig_id}")
    print(f"Access Token: {access_token[:50]}...")
    
elif 'data' in data1 and len(data1['data']) > 0:
    ig_id = data1['data'][0]['id']
    print(f"✅ Found Instagram Account from Business: {ig_id}")
else:
    print("❌ Could not find Instagram Business Account")
    print("Please check that @haus_momster is properly connected to the Facebook Page 'Haus of Momster'")
