import requests

access_token = "EAAL5jFBYV6gBP3mqmWSsXggOVPPi7syfHSNMetXAgQ0O9LdvLlyANZBLEo5wRerVZBNDdXw08rTJBHOnHNOIAOAMI5WFybRZCv9xoIsPirbKHv48cnHid0s7RZCnQZBiN8I1ZBVNg3plXGtU0jjG6pmZAiupe3ZA4YEpuGElNzP8vlSY82ytgMPiVyDqhUwjLz1JMrL99IyNRKAI6Ll0dW6mZCIzTHXLLjmmUPoBNG8pvLoTJGfsIybPwUimKmZA2t7AZDZD"

# Try to get business info
business_id = "3111121135721419"

print("🔍 Checking your business assets...\n")

# Check owned Instagram accounts
url = f"https://graph.facebook.com/v18.0/{business_id}/owned_instagram_accounts?access_token={access_token}"
response = requests.get(url)
data = response.json()

print(f"Instagram Accounts Response: {data}\n")

# Check owned pages
url2 = f"https://graph.facebook.com/v18.0/{business_id}/owned_pages?access_token={access_token}"
response2 = requests.get(url2)
data2 = response2.json()

print(f"Pages Response: {data2}\n")

# Try the asset_id from URL
asset_id = "539473412590615"
url3 = f"https://graph.facebook.com/v18.0/{asset_id}?fields=instagram_business_account,name&access_token={access_token}"
response3 = requests.get(url3)
data3 = response3.json()

print(f"Asset Response: {data3}\n")
