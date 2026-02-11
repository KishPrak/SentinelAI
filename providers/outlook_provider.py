"""
Outlook (Microsoft Graph) webhook provider.
Works via Azure and Azure only

To get emails from Outlook: Microsoft Graph API is required.
To use Microsoft Graph: authentication via Microsoft Azure is required
To test your webhook locally: ngrok exposes localhost to the internet so Microsoft Graph can call it.

"""

from fastapi import Request, HTTPException
from providers.base import WebhookProvider
from fastapi.responses import PlainTextResponse


class OutlookProvider(WebhookProvider):

    TEST_ACCESS_TOKEN = "eyJ0eXAiOiJKV1QiLCJub25jZSI6Im9hS2pIY2gxSmo5WFFsRkJGUzhURVhRRmV0dmphWDZJU2IxSTdXd2NFb1EiLCJhbGciOiJSUzI1NiIsIng1dCI6IlBjWDk4R1g0MjBUMVg2c0JEa3poUW1xZ3dNVSIsImtpZCI6IlBjWDk4R1g0MjBUMVg2c0JEa3poUW1xZ3dNVSJ9.eyJhdWQiOiJodHRwczovL2dyYXBoLm1pY3Jvc29mdC5jb20iLCJpc3MiOiJodHRwczovL3N0cy53aW5kb3dzLm5ldC8xZGM4ZGFhNC0xZTg3LTQ0MWEtYjAyNS0zNTU5YjcxYTBhNGIvIiwiaWF0IjoxNzcwNTUzMjEwLCJuYmYiOjE3NzA1NTMyMTAsImV4cCI6MTc3MDU1NzExMCwiYWlvIjoiazJaZ1lPZzNxL3ZFdnZ5a2VNWXk2N0tMRjN2RkFBPT0iLCJhcHBfZGlzcGxheW5hbWUiOiJXZWJob29rVGVzdCIsImFwcGlkIjoiZTQzMzUwYjEtMGEzNy00MDJhLTllZjAtMDY4NjVhMDJkNjAyIiwiYXBwaWRhY3IiOiIxIiwiaWRwIjoiaHR0cHM6Ly9zdHMud2luZG93cy5uZXQvMWRjOGRhYTQtMWU4Ny00NDFhLWIwMjUtMzU1OWI3MWEwYTRiLyIsImlkdHlwIjoiYXBwIiwib2lkIjoiMjBkN2M2MGYtOWM4OS00NzQ0LWI2NDktMDBiYWFkZWZiZDRlIiwicmgiOiIxLkFVOEFwTnJJSFljZUdrU3dKVFZadHhvS1N3TUFBQUFBQUFBQXdBQUFBQUFBQUFBQUFBQlBBQS4iLCJzdWIiOiIyMGQ3YzYwZi05Yzg5LTQ3NDQtYjY0OS0wMGJhYWRlZmJkNGUiLCJ0ZW5hbnRfcmVnaW9uX3Njb3BlIjoiRVUiLCJ0aWQiOiIxZGM4ZGFhNC0xZTg3LTQ0MWEtYjAyNS0zNTU5YjcxYTBhNGIiLCJ1dGkiOiJXcGhXVzRwUmgwcV9XUy1xRThTNEFBIiwidmVyIjoiMS4wIiwid2lkcyI6WyIwOTk3YTFkMC0wZDFkLTRhY2ItYjQwOC1kNWNhNzMxMjFlOTAiXSwieG1zX2FjZCI6MTc3MDU1MDQ5MCwieG1zX2FjdF9mY3QiOiIzIDkiLCJ4bXNfZnRkIjoiQmFEZkVKeTBWeFBUc19WcHE2X01yeklHWjI4VXZybHJjWTlwZW12UGh4SUJjM2RsWkdWdVl5MWtjMjF6IiwieG1zX2lkcmVsIjoiNyA4IiwieG1zX3JkIjoiMC40MkxsWUJKaTlCY1M0V0FYRXVqZjVNTjlrSC12VzBQYWh3ZDlueWFzQUlweUNnbW9QQzJ2NDFLNzU3YmxsZmlaaFl1dHdvR2lIRUlDekF3UWNBQktBMFc1aFFUNDk4MkxMTDJ6MVdEN2thQVB1bkxpZHdBIiwieG1zX3N1Yl9mY3QiOiIzIDkiLCJ4bXNfdGNkdCI6MTc3MDU0OTY3MCwieG1zX3RudF9mY3QiOiIzIDEwIn0.QVQfmv5pofS2LQwgQwtu6g5tPrP1UMDo36Gh7eztOTmi7iA8idtUrduEYMrEnEhTizztdwWipwr_qI6j4WgpiqUN5cForWZcHK_rYaWG4ImWYx18znHPMvKIZOFRH7s5UBcimrNZb-dAuOEwrf8y87Bf4VOxk24VRAfsdG77XWBvJ-eX9wYrQ2sK3EPY5DjAB4tXJisgcwkSB8j_sKDCQXkieAS3DoA8RbSN9VXpGNZyj6PZTZBBVIBrZevxRlWLt7TG_RdMho3Mbroc9caHRr2YZp8tbx_Udp2VpkIdUdP3OOrrCPxWO613F3qaJwaHPqk7ziP44m7uKas6xSdOiw"
    async def verify(self, request: Request, body: bytes):

        validation_token = request.query_params.get("validationToken")
        if validation_token:
            return PlainTextResponse(content=validation_token)

        auth_header = request.headers.get("Authorization")
        if not auth_header:
            auth_header = f"Bearer {self.TEST_ACCESS_TOKEN}"

    async def extract_message(self, payload: dict):
        value = payload.get("value", [])
        if not value:
            return None

        return value[0]  # Simplified
