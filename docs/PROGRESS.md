# Project Progress Log

**Project:** API Change Impact & Failure Detection Platform

Is file mein har step tabhi add hota hai jab wo test hokar sahi nikle. Project ke end mein isi file se PDF banegi.

## Summary

| Step | Kaam | Week | Date | Status |
|---|---|---|---|---|
| 1 | Docker setup chalana, migrate aur health check | Week 1 se pehle | 24 Dec 2026 | Done |
| 2 | Git repo banana aur GitHub par push | Week 1 se pehle | 24 Dec 2026 | Done |
| 3 | Register, login aur refresh API | Week 1 | 24 Dec 2026 | Done |
| 4 | Endpoint model aur CRUD API | Week 1 | 24 Dec 2026 | Done |
| 5 | TiDB par migrations aur tests check karna | Week 1 | 24 Dec 2026 | Done (local TiDB par, cloud baaki) |

---

## Step 1: Docker setup, migrate aur health check

**Date:** 24 December 2026

### Kya kiya

Project ka starting setup (Docker Compose, Django project, custom `User` model, health check) pehle se bana hua tha. Is step mein use pehli baar chalaya aur test kiya.

1. Docker se MySQL, Redis aur Django backend ke containers build karke start kiye.
2. Database mein migrations lagayi, jisse tables bani.
3. Health check URL aur tests chalaye.

### Kyun kiya

Naya code likhne se pehle pakka karna tha ki Django, MySQL aur Redis aapas mein sahi connect ho rahe hain.

### Commands

```bash
docker compose up -d --build
docker compose exec backend python manage.py migrate
curl http://localhost:8000/api/health/
docker compose exec backend pytest -v
```

### Result

| Check | Result |
|---|---|
| Containers | MySQL, Redis aur backend teeno chal rahe hain |
| Migrations | Saari 19 lag gayi |
| Health check | `200 OK`, database aur redis dono `ok` |
| Pytest | 2 tests, dono pass |
| Django system check | Koi issue nahi |

### Errors aur fixes

Koi error nahi aaya. Koi code change nahi karna pada.

### Important files

| File | Kaam |
|---|---|
| `docker-compose.yml` | Teeno services ko saath mein chalata hai |
| `backend/Dockerfile` | Django ka image banata hai |
| `backend/config/settings.py` | Database, JWT aur apps ki settings |
| `backend/config/urls.py` | Health check endpoint |
| `backend/accounts/models.py` | Email se login wala `User` model |

### Kya seekha

- **Health check:** Ye MySQL par `SELECT 1` aur Redis par `ping` chalata hai. Isse pata chalta hai ki Django dono se connect ho pa raha hai, sirf ye nahi ki server on hai.
- **Start order:** Backend tabhi start hota hai jab MySQL `healthy` ho. Warna Django database ready hone se pehle connect karne ki koshish karta.
- **Migrations:** Django models ko database tables mein badalti hain.

---

## Step 2: Git repo aur GitHub par push

**Date:** 24 December 2026

### Kya kiya

1. GitHub par khaali public repo `api-impact-monitor` banaya.
2. Project folder mein Git shuru kiya aur saari files add ki.
3. Commit se pehle check kiya ki `.env` list mein nahi hai.
4. Pehla commit banaya aur GitHub par push kiya.

### Kyun kiya

Code ka backup rahe, har step ki history bane, aur recruiters project dekh sakein.

### Commands

```bash
git init
git add .
git status
git commit -m "Set up Docker, Django and React project"
git remote add origin https://github.com/Nitinpatel2532/api-impact-monitor.git
git push -u origin main
```

### Result

| Check | Result |
|---|---|
| Pehla commit | `ba3a2de`, 87 files |
| GitHub | Local aur GitHub par same commit hai |
| `.env` | GitHub par nahi gayi |

### Errors aur fixes

Koi error nahi aaya.

### Important files

| File | Kaam |
|---|---|
| `.gitignore` | Batata hai ki kaunsi files Git mein nahi jaani chahiye, jaise `.env` |
| `.env.example` | Dikhata hai ki `.env` mein kaunsi values chahiye |

### Kya seekha

- **Commit aur push:** Commit changes ko computer par save karta hai, push unhe GitHub par bhejta hai.
- **`.env` kyun nahi:** Isme passwords aur secret key hoti hai. Ek baar push ho jaaye to file delete karne ke baad bhi purani history mein rehti hai.
- **Khaali repo kyun:** GitHub par README pehle se hota to dono jagah ki history alag hoti aur pehla push reject ho jaata.

---

## Step 3: Register, login aur refresh API

**Date:** 24 December 2026

### Kya kiya

| Method | URL | Kaam |
|---|---|---|
| POST | `/api/auth/register/` | Email aur password se naya account |
| POST | `/api/auth/login/` | Access aur refresh token deta hai |
| POST | `/api/auth/refresh/` | Refresh token se naya access token |

### Kyun kiya

Aage har endpoint kisi ek user ka hoga. Isliye pehle pata hona chahiye ki request kaunsa user bhej raha hai.

### Commands

```bash
docker compose exec backend pytest -v
```

### Result

| Check | Result |
|---|---|
| Pytest | 18 tests, sab pass (16 naye) |
| Register | `201`, response mein password nahi aata |
| Same email dobara | `400` |
| Login | `200`, dono tokens mile |
| Galat password | `401` |
| Refresh | `200`, naya access token mila |

### Errors aur fixes

Koi error nahi aaya.

### Important files

| File | Kaam |
|---|---|
| `backend/accounts/serializers.py` | Email aur password check karta hai, user banata hai |
| `backend/accounts/views.py` | Register aur login views |
| `backend/accounts/urls.py` | Teeno auth URLs |
| `backend/tests/test_auth.py` | Auth ke tests |

### Kya seekha

- **Password hashing:** `create_user` password ko hash karke save karta hai. Asli password database mein kabhi nahi jaata.
- **Do tokens kyun:** Access token 30 minute chalta hai, to chori hone par nuksaan kam hota hai. Refresh token 7 din chalta hai, isliye user ko baar-baar login nahi karna padta.
- **`AllowAny`:** Baaki har API login maangti hai. Register ko khula rakhna padta hai, kyunki naye user ke paas token nahi hota.
- **Lowercase email:** Local MySQL chhote-bade letters ko same maanta hai, lekin har database aisa nahi karta. Isliye register aur login dono email ko lowercase karte hain.

---

## Step 4: Endpoint model aur CRUD API

**Date:** 24 December 2026

### Kya kiya

| Method | URL | Kaam |
|---|---|---|
| GET, POST | `/api/endpoints/` | Apne endpoints ki list, naya add karna |
| GET, PATCH, DELETE | `/api/endpoints/{id}/` | Ek endpoint dekhna, edit, delete |

1. `Endpoint` model aur uski migration banayi.
2. Har user ko sirf uska apna data dikhaya.
3. Headers ko database mein encrypt kiya. API response mein sirf header ke naam aate hain, values nahi.

### Kyun kiya

User yahin batata hai ki kaunsi API monitor karni hai. Aage ke saare features (checks, schema changes, alerts) isi model se judenge.

### Commands

```bash
docker compose up -d
docker compose exec backend python manage.py makemigrations endpoints
docker compose exec backend python manage.py migrate
docker compose exec backend pytest -v
```

`.env` mein nayi value `FIELD_ENCRYPTION_KEY` judi hai. `.env` badalne ke baad `docker compose up -d` chalana padta hai, tabhi container nayi value padhta hai.

### Result

| Check | Result |
|---|---|
| Pytest | 35 tests, sab pass (17 naye) |
| User B, User A ka endpoint khole, edit ya delete kare | `404` |
| User B ki list | Khaali |
| Bina login | `401` |
| Database mein headers | Encrypted |

### Errors aur fixes

Project mein koi error nahi aaya.

### Important files

| File | Kaam |
|---|---|
| `backend/endpoints/models.py` | `Endpoint` model |
| `backend/endpoints/fields.py` | Headers ko encrypt aur decrypt karne wala field |
| `backend/endpoints/serializers.py` | Data check karta hai, header values chhupata hai |
| `backend/endpoints/views.py` | CRUD API aur user ka filter |
| `backend/tests/test_endpoints.py` | Endpoint ke tests |

### Kya seekha

- **User isolation:** `get_queryset` sirf logged-in user ke endpoints deta hai. List, edit aur delete sab isi se guzarte hain, isliye ek jagah filter lagana kaafi hai.
- **`404` kyun, `403` kyun nahi:** `403` se pata chal jaata ki wo endpoint maujood hai. `404` ye bhi nahi batata.
- **Owner token se:** Request body mein koi doosri user id bheje to bhi endpoint token wale user ka hi banta hai.
- **Encryption aur hashing:** Password hash hota hai, kyunki use wapas padhna nahi padta. Headers encrypt hote hain, kyunki API call karte waqt asli value chahiye.
- **Encryption key:** Key kho jaaye ya badal jaaye to purane headers padhe nahi ja sakte.

---

## Step 5: TiDB par migrations aur tests

**Date:** 24 December 2026

### Kya kiya

1. TiDB v8.5.0 ko Docker mein ek temporary container mein chalaya.
2. Saari migrations aur saare tests uspar chalaye.
3. Check ke baad container hata diya. `docker-compose.yml` nahi badla.
4. `.gitignore` mein `.env.*` joda, taaki TiDB ki details wali `.env.tidb` file Git mein na jaaye.

### Kyun kiya

Computer par MySQL hai, lekin live site par TiDB hoga. Dono 100% same nahi hain, isliye deploy se pehle pata hona chahiye ki code dono par chalta hai.

### Commands

```bash
docker run -d --name tidb-temp-check --network api-impact-monitor_default --memory 2g pingcap/tidb:v8.5.0

# Pehle TiDB mein api_monitor naam ka khaali database banaya, phir:
docker compose exec -e MYSQL_HOST=tidb-temp-check -e MYSQL_PORT=4000 -e MYSQL_USER=root -e MYSQL_PASSWORD= backend python manage.py migrate
docker compose exec -e MYSQL_HOST=tidb-temp-check -e MYSQL_PORT=4000 -e MYSQL_USER=root -e MYSQL_PASSWORD= backend pytest

docker rm -f -v tidb-temp-check
```

### Result

| Check | Result |
|---|---|
| Migrations | Saari 20 lag gayi |
| Pytest | 35 tests, sab pass |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| TiDB Cloud par naya account nahi bana. GitHub aur Google se `signup_disabled`, email se `500` error aaya | Dikkat TiDB ke server ki taraf thi. Isliye TiDB ko local Docker mein chalakar check kiya |

### Abhi baaki hai

TiDB Cloud ka account, uska SSL connection, aur cloud par migrations. Ye Week 6 ke deployment se pehle karna hai.

### Kya seekha

- **MySQL-compatible:** TiDB MySQL ki tarah hi baat karta hai, isliye Django ka MySQL backend bina code badle chal gaya. Sirf host, port aur user badle.
- **Collation ka fark:** Local MySQL `Dev@Example.com` aur `dev@example.com` ko same maanta hai, TiDB default mein alag maanta hai. Email ko lowercase karne ki wajah se login dono par sahi chalta hai.
- **Environment variables ka fayda:** Database ki details code mein nahi hain, isliye bina code badle doosre database par test ho gaya.
