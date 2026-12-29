# Demo Video Script

**Length:** 2 to 3 minutes. Record it on your computer, because the dummy API with the editable response only exists there.

## Before you record

1. Start everything: `docker compose up -d`, then `npm run dev` in `frontend`.
2. Reset the dummy API (PowerShell):

   ```powershell
   Invoke-RestMethod -Method Post http://localhost:9000/reset
   ```

3. Create a new account with a made-up address such as `demo@example.com`, so your own email is not in the video.
4. Open these tabs: the live site, the local app at http://localhost:5173 and Mailpit at http://localhost:8025.
5. Open a PowerShell window with a large font. Close `.env`, Render, GitHub secrets and anything private.
6. Practise once, then run the reset command again and use a new account for the recording.

## The script

| Time | On screen | Say |
|---|---|---|
| 0:00 | README on GitHub | "Hi, I'm Nitin. This is my API Impact Monitor. An API can return 200 OK and still break your app, because a field was removed or its type changed. My project finds that change and tells you which part of your app is affected." |
| 0:20 | Live site, login page | "It is live on free hosting. I'll show the demo on my computer, because there I can change the API's response." |
| 0:30 | Local app: **Endpoints > Add endpoint**. Name `Products API`, URL `http://dummy-api.test:9000/products`, then **Save** | "I add an API to monitor. It is checked automatically, every five minutes here." |
| 0:50 | Impact mapping: module `Checkout page`, field `data.price`, then **Add mapping** | "I tell the app that my checkout page uses the price field." |
| 1:05 | **Check now** | "The first check saves the structure of the response." |
| 1:15 | PowerShell: command 1 | "Now the API team changes price from a number to text. The API still returns 200 OK." |
| 1:25 | **Check now**, then open **Changes** | "The app marks it as a breaking change, and it names the checkout page." |
| 1:45 | Mailpit: open the email | "I also get an email with the same details." |
| 2:00 | PowerShell: command 2. **Check now** two times, then open **Incidents** | "If the API goes down, an incident opens after two failures in a row. One short network problem does not send an alert." |
| 2:20 | PowerShell: command 3. **Check now**, then **Incidents** | "When it works again, the incident closes by itself." |
| 2:30 | README, architecture diagram | "The backend is Django REST Framework. Celery and Redis run the checks, and the frontend is React. When the free server sleeps, GitHub Actions runs the checks. The link and the code are below. Thank you." |

## Commands

**1. Change `price` from a number to text**

```powershell
Invoke-RestMethod -Method Put http://localhost:9000/products -Body '{"data": {"price": "100", "currency": "INR", "email": "shop@example.com", "items": [{"name": "Pen", "price": 10, "qty": 5}]}}'
```

**2. Take the API down**

```powershell
Invoke-RestMethod -Method Put http://localhost:9000/status -Body '{"status": 500}'
```

**3. Bring it back**

```powershell
Invoke-RestMethod -Method Put http://localhost:9000/status -Body '{"status": 200}'
```

## Tips

- The email can take up to a minute. Cut the waiting time out of the video.
- Record with Windows Snipping Tool (**Win + Shift + R**) or OBS Studio, both are free. Check that your microphone is recorded.
- Upload to YouTube as **Unlisted**, then add the link to the README.
