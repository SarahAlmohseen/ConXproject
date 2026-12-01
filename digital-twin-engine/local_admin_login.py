from getpass import getpass
from supabase import create_client
from config import settings

publishable_key = getpass("Supabase Publishable Key: ")

client = create_client(
    settings.supabase_url,
    publishable_key
)

password = getpass("Admin Password: ")

response = client.auth.sign_in_with_password({
    "email": "admin@conx.example",
    "password": password
})

print("\nADMIN ACCESS TOKEN:\n")
print(response.session.access_token)
