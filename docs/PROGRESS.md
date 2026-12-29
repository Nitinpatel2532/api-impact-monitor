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
| 6 | URL safety, CheckResult aur check-now API | Week 2 | 28 Dec 2026 | Done |
| 7 | Incident, run_due_checks command aur history APIs | Week 2 | 28 Dec 2026 | Done |
| 8 | Celery worker aur Beat se automatic checks | Week 2 | 28 Dec 2026 | Done |
| 9 | Dummy API, jiska response badal sakte hain | Week 3 | 28 Dec 2026 | Done |
| 10 | Schema extractor aur comparator | Week 3 | 28 Dec 2026 | Done |
| 11 | SchemaVersion, SchemaChange aur changes API | Week 3 | 28 Dec 2026 | Done |
| 12 | ImpactMapping API aur affected modules | Week 4 | 28 Dec 2026 | Done |
| 13 | Email alerts: down, wapas up aur breaking change | Week 4 | 28 Dec 2026 | Done |
| 14 | React: login, register aur token refresh | Week 5 | 28 Dec 2026 | Done |
| 15 | React: endpoints ki list, form aur detail page | Week 5 | 28 Dec 2026 | Done |
| 16 | Dashboard, summary API aur charts | Week 5 | 28 Dec 2026 | Done |
| 17 | Changes aur Incidents ki screens | Week 5 | 28 Dec 2026 | Done |
| 18 | Free limits check aur production settings | Week 6 | 28 Dec 2026 | Done |
| 19 | Render, TiDB Cloud aur Brevo par live deploy | Week 6 | 28 Dec 2026 | Done |
| 20 | GitHub Actions se scheduled checks | Week 6 | 29 Dec 2026 | Done |
| 21 | README aur screenshots | Week 6 | 29 Dec 2026 | Done |
| 22 | Demo video aur Week 6 recap | Week 6 | 29 Dec 2026 | Script aur recap taiyar, video baaki |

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

---

## Week 1 Recap

### Kya-kya bana

| Kaam | Kahan hai |
|---|---|
| Docker setup: MySQL, Redis, Django | `docker-compose.yml`, `backend/Dockerfile` |
| Health check | `backend/config/urls.py` |
| Email se login wala custom `User` model | `backend/accounts/models.py` |
| Register, login aur refresh API | `backend/accounts/` |
| `Endpoint` model aur CRUD API | `backend/endpoints/` |
| Headers ka encryption | `backend/endpoints/fields.py` |
| 35 automatic tests | `backend/tests/` |
| MySQL aur TiDB dono par check | Step 5 |

### Request ka safar

1. User login karta hai aur access token paata hai.
2. Har request ke header mein token bhejta hai: `Authorization: Bearer <token>`.
3. `JWTAuthentication` token check karke user pehchaanta hai.
4. `IsAuthenticated` bina login wali request ko `401` deta hai.
5. `get_queryset` sirf us user ke endpoints nikaalta hai.
6. Serializer data check karta hai aur JSON response banata hai.

### Week 1 ka check

| Check | Result |
|---|---|
| Register, login aur endpoint add hota hai | Pass |
| User A aur User B ek doosre ke endpoints nahi dekh sakte | Pass |
| Migrations aur tests TiDB par chalte hain | Pass (local TiDB) |
| TiDB Cloud par migrations | Baaki, Week 6 se pehle |

---

## Week 1 Interview Questions

### Project aur Docker

**1. Ye project kya karta hai?**

Ye APIs ko automatic monitor karega. API down ho ya uska JSON structure badle, to batayega ki change breaking hai ya safe, aur app ka kaunsa module toot sakta hai. Week 1 mein iska base bana: login aur endpoints ka CRUD.

**2. Docker Compose kyun use kiya?**

Project ko MySQL, Redis aur Django teeno chahiye. Compose se ek command mein teeno sahi version ke saath chal jaate hain, aur har computer par setup same rehta hai.

**3. Backend MySQL ke ready hone ka wait kaise karta hai?**

MySQL container par `healthcheck` laga hai, aur backend mein `depends_on` ke saath `condition: service_healthy` hai. Sirf container start hona kaafi nahi, kyunki MySQL ko andar se ready hone mein time lagta hai.

**4. `.env` file GitHub par kyun nahi daali?**

Usmein passwords aur secret keys hain. Git history mein ek baar chali jaaye to file delete karne par bhi purane commits mein rehti hai. Isliye GitHub par sirf `.env.example` hai, jisme sample values hain.

### Login aur security

**5. JWT kya hai aur kaise kaam karta hai?**

JWT ek signed token hai jisme user id aur expiry hoti hai. Server login par ise banata hai, aur har request mein signature check karta hai. Token koi badle to signature match nahi hoga. JWT signed hota hai, encrypted nahi, isliye usmein password jaisi cheez nahi rakhte.

**6. Access aur refresh token alag kyun hain?**

Access token har request mein jaata hai, isliye sirf 30 minute chalta hai. Chori ho to nuksaan kam hota hai. Refresh token 7 din chalta hai aur sirf naya access token lene ke kaam aata hai.

**7. Custom `User` model kyun banaya, aur shuru mein hi kyun?**

Login username ki jagah email se chahiye tha. Django mein baad mein User model badalna mushkil hai, kyunki doosri tables ki foreign keys usse judi hoti hain.

**8. Password database mein kaise save hota hai?**

`create_user` andar `set_password` chalata hai, jo password ko salt ke saath hash karta hai. Login par diye gaye password ka hash banakar match karte hain. Asli password kahin save nahi hota.

**9. Hashing aur encryption mein kya fark hai? Dono kahan use kiye?**

Hash se asli value wapas nahi milti, encryption mein key se mil jaati hai. Password sirf match karna hota hai, isliye hash kiya. Headers ki asli value API call mein bhejni hoti hai, isliye Fernet se encrypt kiya.

**10. Koi register request mein `is_superuser: true` bheje to kya hoga?**

Kuch nahi, normal user hi banega. Serializer sirf `email` aur `password` leta hai, baaki fields ignore ho jaate hain. Iska test bhi likha hai.

### Endpoint API

**11. User A ko User B ka data dikhne se kaise roka?**

`get_queryset` mein `filter(user=self.request.user)` lagaya. List, detail, edit aur delete sab isi se guzarte hain, isliye filter ek hi jagah lagana pada. Naya endpoint banate waqt owner token se aata hai, request body se nahi.

**12. Doosre user ka endpoint kholne par `403` ki jagah `404` kyun?**

`403` se pata chal jaata ki us id ka endpoint maujood hai. `404` se kuch pata nahi chalta. `401` alag hai, wo tab aata hai jab login hi nahi hai.

**13. Serializer aur ViewSet ka kya kaam hai?**

Serializer JSON aur model ke beech ka kaam karta hai: data check karna, save karna aur response banana. ViewSet list, create, update aur delete ka logic ek class mein deta hai. Router us class se URLs bana deta hai.

### Database aur testing

**14. Migration kya hoti hai?**

Migration model ke changes ko database tables tak pahunchati hai. `makemigrations` change ki file banata hai aur `migrate` use database par lagata hai. Files Git mein rehti hain, isliye har jagah tables same banti hain.

**15. Local par MySQL aur live par TiDB hai, to kaise pata ki code dono par chalega?**

Migrations aur saare tests dono par chalaye. Ek fark ye hai ki hamara local MySQL email mein chhote-bade letters ko same maanta hai, TiDB default mein nahi. Isliye email hamesha lowercase karke save aur compare karte hain.

---

## Step 6: URL safety, CheckResult aur check-now API

**Date:** 28 December 2026

### Kya kiya

| Method | URL | Kaam |
|---|---|---|
| POST | `/api/endpoints/{id}/check-now/` | Endpoint ko turant check karta hai aur result deta hai |

1. URL validator banaya, jo localhost, private aur internal IP block karta hai.
2. `CheckResult` model aur uski migration banayi.
3. Service banayi jo API call karke status, response time aur error save karti hai.

### Kyun kiya

Server user ke diye URL par call karta hai. Bina check ke koi internal URL dekar hamare server se andar ka network khulwa sakta tha. Is attack ko SSRF kehte hain.

### Commands

```bash
docker compose exec backend python manage.py makemigrations monitoring
docker compose exec backend python manage.py migrate
docker compose exec backend pytest -v
```

### Result

| Check | Result |
|---|---|
| Pytest | 65 tests, sab pass (30 naye) |
| Asli public API ka check | `200`, response time save hua |
| Jo page nahi hai | `404`, failure save hua |
| `169.254.169.254` wala URL save karna | `400` |
| Redirect wali site | `301` mila, follow nahi hua |
| Galat SSL certificate | Block hua |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| 4 tests fail hue: `'NoneType' object has no attribute 'close'` | Galti test ke fake response mein thi, service mein nahi. Usmein khaali body (`BytesIO`) di |

### Important files

| File | Kaam |
|---|---|
| `backend/endpoints/validators.py` | URL ka IP nikaalkar check karta hai |
| `backend/monitoring/services.py` | API call karta hai aur result save karta hai |
| `backend/monitoring/models.py` | `CheckResult` model |
| `backend/endpoints/views.py` | `check-now` API |
| `backend/tests/conftest.py` | Tests ke liye nakli DNS |
| `backend/tests/test_monitoring.py` | Is step ke tests |

### Kya seekha

- **IP check, naam nahi:** `internal.example.com` jaisa naam bhi private IP par ja sakta hai. Isliye pehle DNS se IP nikaalte hain, phir IP check karte hain.
- **Do baar check:** URL save hone ke baad uska DNS badal sakta hai. Isliye har call se pehle dobara check hota hai.
- **DNS rebinding:** Check ke baad `requests` DNS dobara poochta, to doosri baar private IP aa sakta tha. Isliye usi IP se connect karte hain jo check hua, aur asli hostname `Host` header aur SSL check mein dete hain.
- **Redirect band kyun:** Public site redirect karke internal URL par bhej sakti hai.
- **Failure bhi ek result hai:** Timeout ya connection error par program rukta nahi, `is_success=False` ke saath result save hota hai.
- **Index:** `(endpoint, checked_at)` par index hai, kyunki history hamesha ek endpoint ki, time ke order mein padhi jaayegi.

---

## Step 7: Incident, run_due_checks command aur history APIs

**Date:** 28 December 2026

### Kya kiya

| Method | URL | Kaam |
|---|---|---|
| GET | `/api/endpoints/{id}/results/` | Ek endpoint ki check history |
| GET | `/api/incidents/` | Apne saare endpoints ke incidents |

1. `Incident` model banaya. Lagataar 2 failures par khulta hai, pehle success par band hota hai.
2. `run_due_checks` command banayi, jo sirf due aur active endpoints check karti hai.
3. Dono history APIs mein ek page par 50 rows rakhi.
4. Interval badalne par agla check turant due ho jaata hai.

### Kyun kiya

Ek chhoti network problem ko outage nahi maanna chahiye. Command isliye chahiye ki live site soyi ho to GitHub Actions bina Celery ke checks chala sake.

### Commands

```bash
docker compose exec backend python manage.py makemigrations monitoring -n incident
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py run_due_checks
docker compose exec backend pytest -v
```

### Result

| Check | Result |
|---|---|
| Pytest | 79 tests, sab pass (14 naye) |
| Do commands ek saath, 2 due endpoints | Har endpoint ek hi baar check hua |
| 6 failing checks ek saath | Ek hi incident bana |
| URL theek karke dobara check | Incident band hua |
| User B, User A ke results ya incidents dekhe | `404` aur khaali list |

### Errors aur fixes

Koi error nahi aaya.

### Important files

| File | Kaam |
|---|---|
| `backend/monitoring/services.py` | Incident kholna aur band karna, due endpoints chunna |
| `backend/monitoring/models.py` | `Incident` model |
| `backend/monitoring/management/commands/run_due_checks.py` | Bina Celery ke checks |
| `backend/monitoring/views.py` | Incidents ki API |
| `backend/monitoring/pagination.py` | Ek page par 50 rows |
| `backend/tests/test_incidents.py` | Is step ke tests |

### Kya seekha

- **2 failures kyun:** Ek failure network ki chhoti dikkat ho sakti hai. Badle mein outage ka pata ek check der se chalta hai. `started_at` phir bhi pehle failure ka time hota hai.
- **Row lock:** `select_for_update` endpoint ki row lock karta hai. Do checks ek saath fail hon to doosra pehle ke khatam hone ka wait karta hai, isliye do incidents nahi bante.
- **API call lock ke bahar:** Call 10 second se zyada le sakti hai. Itni der database lock rakhna galat hota, isliye lock sirf result save karte waqt lagta hai.
- **Pehle claim, phir check:** Check se pehle hi `next_check_at` aage badh jaata hai. Do runs saath chalein to ek hi run us row ko update kar paata hai.
- **Pagination:** Har minute check ho to ek din mein 1440 rows banti hain. Sab ek saath bhejna slow hota.

---

## Step 8: Celery worker aur Beat se automatic checks

**Date:** 28 December 2026

### Kya kiya

1. Celery ko Django aur Redis se joda.
2. Do tasks banaye: `dispatch_due_checks` due endpoints ko queue mein daalta hai, `check_endpoint` ek endpoint check karta hai.
3. Docker Compose mein `worker` aur `beat` services jodi.

### Kyun kiya

Checks user ke bina, background mein chalne chahiye. Har endpoint ka alag task hai, isliye ek slow API baaki sab ko nahi rokti.

### Commands

```bash
docker compose up -d --build
docker compose logs -f worker beat

# worker aur beat code change apne aap nahi uthate
docker compose restart worker beat
```

### Result

| Check | Result |
|---|---|
| Pytest | 84 tests, sab pass (5 naye) |
| 1 minute interval wale 2 endpoints | 14:20:00 aur 14:21:00 par apne aap check hue |
| `404` dene wala endpoint | 2 checks ke baad incident apne aap khula |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| Worker start hote hi band: `Redis transport requires redis-py versions 6.1.0 or later. You have 5.3.1` | `requirements.txt` mein `redis>=6.4,<7` kiya |
| Code padhte waqt mila: Beat kuch millisecond pehle aa jaaye to endpoint due nahi maana jaata, aur 1 minute ka interval 2 minute ban jaata | `next_check_at` ko poore minute se gina, aur Beat ko `crontab()` se har minute ki shuruaat par chalaya |

### Important files

| File | Kaam |
|---|---|
| `backend/config/celery.py` | Celery app |
| `backend/config/settings.py` | Redis ka URL, time limit aur Beat ka schedule |
| `backend/monitoring/tasks.py` | Dono tasks |
| `docker-compose.yml` | `worker` aur `beat` services |
| `backend/tests/test_tasks.py` | Is step ke tests |

### Kya seekha

- **Beat aur worker:** Beat sirf time par task bhejta hai, khud kaam nahi karta. Worker queue se task uthakar chalata hai.
- **Beat ek hi:** Do Beat chalein to har task do baar jaayega.
- **Task mein id, object nahi:** Task sirf `endpoint.id` leta hai. Worker database se taaza data padhta hai, aur encrypted headers khule roop mein Redis mein nahi jaate.
- **`expires`:** Worker der tak band rahe to purane tasks chhod diye jaate hain, warna chalu hote hi sab ek saath chalte.

---

## Week 2 Recap

### Kya-kya bana

| Kaam | Kahan hai |
|---|---|
| Internal URLs ka block | `backend/endpoints/validators.py` |
| API call, result aur incident ka logic | `backend/monitoring/services.py` |
| `CheckResult` aur `Incident` models | `backend/monitoring/models.py` |
| `check-now`, `results` aur `incidents` APIs | `backend/endpoints/views.py`, `backend/monitoring/views.py` |
| Bina Celery wali command | `backend/monitoring/management/commands/run_due_checks.py` |
| Automatic checks | `backend/config/celery.py`, `backend/monitoring/tasks.py` |
| 84 automatic tests | `backend/tests/` |

### Ek check ka safar

1. Beat har minute `dispatch_due_checks` task Redis mein daalta hai.
2. Worker ye task uthata hai aur due endpoints dhoondhta hai.
3. Har endpoint ka `next_check_at` aage badhta hai aur uska `check_endpoint` task queue mein jaata hai.
4. Worker URL ka IP check karta hai aur usi IP par call karta hai.
5. `CheckResult` save hota hai. Zaroorat ho to `Incident` khulta ya band hota hai.

### Week 2 ka check

| Check | Result |
|---|---|
| `CheckResult` mein rows apne aap aati hain | Pass |
| Lagataar 2 failures par incident khulta hai | Pass |
| Localhost aur private IP block hote hain | Pass |
| Nayi migrations TiDB par | Pass (local TiDB, Step 11 mein check kiya) |

---

## Week 2 Interview Questions

### Celery aur Redis

**1. Celery kyun use kiya?**

API call mein kai second lag sakte hain, aur checks user ke bina bhi chalne chahiye. Celery ye kaam web server ke bahar, background mein karta hai.

**2. Beat, worker aur Redis ka kya kaam hai?**

Beat time par task bhejta hai. Redis task ko queue mein rakhta hai. Worker queue se task uthakar chalata hai.

**3. Dispatch aur check ke alag tasks kyun hain?**

Dispatch sirf queue bharta hai, isliye jaldi khatam hota hai. Har endpoint ka check alag task hai, to kai checks saath chal sakte hain aur ek ki failure doosre ko nahi rokti.

**4. Ek endpoint ek hi waqt par do baar check hone se kaise bacha?**

Check se pehle `next_check_at` aage badhate hain, us condition ke saath ki wo abhi due ho. Do runs saath aayein to update sirf ek ka chalta hai, aur wahi check karta hai.

**5. Worker kuch der band rahe to kya hoga?**

Us dauraan checks nahi honge. Purane tasks `expires` ki wajah se chhod diye jaate hain. Worker wapas aane par naye checks agle minute se chalte hain.

**6. Task mein poora endpoint object kyun nahi bheja?**

Queue mein pada data purana ho sakta hai. Id se worker taaza data padhta hai. Headers mein API keys hoti hain, wo bhi Redis mein nahi jaati.

**7. `run_due_checks` command kyun banayi jab Celery hai?**

Free live site khaali rahne par so jaati hai aur Celery bhi ruk jaata hai. Tab GitHub Actions ye command chalayega. Command aur Celery dono same service functions use karte hain.

### Security

**8. SSRF kya hai aur kaise roka?**

SSRF mein attacker hamare server se internal URL par call karwata hai. Hum host ka IP nikaalkar localhost, private aur reserved ranges block karte hain. Ye save karte waqt aur har call se pehle hota hai.

**9. DNS rebinding kya hai?**

Check ke waqt domain public IP deta hai, aur call ke waqt private IP. Isliye hum usi IP par connect karte hain jo check hua. Asli hostname `Host` header aur SSL certificate check mein jaata hai.

**10. Redirects follow kyun nahi karte?**

Public URL redirect karke internal address par bhej sakta hai. Isliye `301` ko failure maante hain, aur user ko final URL dena hota hai.

### Incidents aur database

**11. Incident 2 failures ke baad kyun khulta hai?**

Ek failure chhoti network problem ho sakti hai. 2 failures se galat alert kam hote hain. Nuksaan ye hai ki asli outage ka pata ek check der se chalta hai.

**12. Do checks saath fail hon to do incidents kyun nahi bante?**

Result save karte waqt `select_for_update` se endpoint ki row lock hoti hai. Doosra check wait karta hai, phir use khula incident mil jaata hai aur naya nahi banta.

**13. API call transaction ke andar kyun nahi hai?**

Call lambi chal sakti hai. Utni der row lock aur database connection fanse rehte. Isliye pehle call hoti hai, phir chhoti transaction mein result save hota hai.

**14. `CheckResult` par index aur pagination kyun hai?**

Is table mein sabse zyada rows aati hain. `(endpoint, checked_at)` index se ek endpoint ki history jaldi milti hai. Pagination se response chhota rehta hai.

### Testing

**15. Internet ke bina monitoring ke tests kaise chalte hain?**

DNS aur network call ko nakli function se badal diya hai. Isse timeout, `500` ya SSL error jab chahein bana sakte hain, aur kisi asli API par depend nahi karna padta.

---

## Step 9: Dummy API

**Date:** 28 December 2026

### Kya kiya

| Method | URL | Kaam |
|---|---|---|
| GET | `http://localhost:9000/products` | Abhi ka response |
| PUT | `http://localhost:9000/products` | Response badalna |
| PUT | `http://localhost:9000/status` | `{"status": 500}` se API down dikhana |
| POST | `http://localhost:9000/reset` | Shuru wala response wapas lana |

1. Dummy API banayi aur Docker Compose mein jodi.
2. URL validator mein sirf `dummy-api.test` ko, sirf development mein, allow kiya.

Monitor mein endpoint add karte waqt URL `http://dummy-api.test:9000/products` dena hai. `localhost:9000` sirf Postman aur browser ke liye hai.

### Kyun kiya

Schema change pakadne ka demo tabhi ho sakta hai jab API ka response apne haath mein ho.

### Commands

```bash
docker compose up -d
docker compose restart worker beat
curl http://localhost:9000/products
docker compose exec backend pytest -v
```

### Result

| Check | Result |
|---|---|
| Pytest | 85 tests, sab pass (1 naya) |
| Dummy API ka endpoint save aur check | `201`, phir check success |
| Status `500` karke check | Failure save hua |
| Doosra private IP save karna | `400` |
| `DEBUG=False` par dummy API | Block |

### Errors aur fixes

Koi error nahi aaya.

### Important files

| File | Kaam |
|---|---|
| `dummy_api/app.py` | Dummy API |
| `docker-compose.yml` | `dummy_api` service |
| `backend/endpoints/validators.py` | Development wali chhoot |

### Kya seekha

- **Standard library:** Itni chhoti API ke liye Flask ki zaroorat nahi thi. Python ka `http.server` kaafi hai, lekin ye production ke liye nahi hai.
- **`localhost` container ke andar:** Worker ke liye `localhost` uska apna container hai. Doosre container ko Docker network ke naam se bulate hain.
- **`.test` naam kyun:** Django ka URL field bina dot wala naam nahi leta. `.test` testing ke liye reserved hai, isliye koi asli website is naam ki nahi ho sakti.
- **Chhoti chhoot:** Poora private network nahi khola, sirf ek host. `DEBUG=False` hote hi wo bhi band.

---

## Step 10: Schema extractor aur comparator

**Date:** 28 December 2026

### Kya kiya

1. Extractor banaya, jo JSON ko field paths aur types mein badalta hai. Values save nahi hoti.
2. Comparator banaya, jo do schemas ka fark nikaal kar har change ko breaking, warning ya safe batata hai.
3. `hash_schema` banaya. Same structure ka hash hamesha same aata hai.

Example: `{"data": {"items": [{"price": 10}]}}` se `data.items[].price` ka type `integer` milta hai.

### Kyun kiya

Ye project ka main part hai. API `200` deti rahe tab bhi ek field hatne se app toot sakti hai, aur sirf status code dekhkar ye pata nahi chalta.

### Commands

```bash
docker compose exec backend pytest -v tests/test_schemas.py
```

### Result

| Check | Result |
|---|---|
| Pytest | 124 tests, sab pass (39 naye) |
| Saare 6 rules | Upar ke level par aur list ke andar, dono jagah sahi |
| Dummy API se `price` hataya | `data.price`, removed, breaking |
| Dummy API reset ki | Koi change nahi, hash bhi same |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| 3 tests fail hue. Object list ban jaaye to `field` ke saath `field[]` bhi alag change ban raha tha | List ke items ko alag field ki tarah removed ya added report karna band kiya |

### Important files

| File | Kaam |
|---|---|
| `backend/schemas/extractor.py` | JSON se schema aur hash |
| `backend/schemas/comparator.py` | Do schemas ka fark aur severity |
| `backend/tests/test_schemas.py` | Har rule aur khaas cases ke tests |

### Kya seekha

- **Khaali list ka matlab field hatna nahi:** `items: []` mein `price` dikhta nahi, lekin hata bhi nahi hai. Isliye field ko tabhi removed maante hain jab uska parent abhi bhi object ho.
- **Ek path ke kai types:** List ke ek item mein `qty` 5 aur doosre mein `null` ho sakta hai. Isliye har path ke saath types ki list rakhi hai.
- **Sirf upar wala field:** Poora `seller` object hate to ek hi change banta hai, uske har field ka alag nahi.
- **`bool` pehle check:** Python mein `True` ek `int` bhi hai. `bool` baad mein check karte to `true` ka type integer aata.
- **Pure functions:** Dono files database aur network use nahi karti, isliye 39 tests 1 second se kam mein chalte hain.

### Limit

List ke sirf kuch items mein koi field ho aur wo items agle response mein na hon, to field removed dikhega. Ulta, field sirf kuch items se hate to pata nahi chalega.

---

## Step 11: SchemaVersion, SchemaChange aur changes API

**Date:** 28 December 2026

### Kya kiya

| Method | URL | Kaam |
|---|---|---|
| GET | `/api/endpoints/{id}/changes/` | Ek endpoint ke schema changes, purane aur naye type ke saath |

1. `SchemaVersion` aur `SchemaChange` models banaye.
2. Har check ke baad 2xx JSON response ka schema pichhle version se compare hota hai.
3. Naya version tabhi banta hai jab structure badle.
4. `merge_schemas` banaya, jo wo jaankari yaad rakhta hai jo naye response mein dikhi nahi.
5. Response ki limit rakhi: 1 MB size, 30 level gehrai.

### Kyun kiya

Step 10 ke functions sirf compare karte the. Ab ye automatic checks se jude hain, to change apne aap pakda aur save hota hai.

### Commands

```bash
docker compose exec backend python manage.py makemigrations schemas
docker compose exec backend python manage.py migrate
docker compose restart worker beat
docker compose exec backend pytest -v
```

### Result

| Check | Result |
|---|---|
| Pytest | 149 tests, sab pass (25 naye) |
| Dummy API se `price` hataya | Agle automatic check mein `data.price`, removed, breaking save hua |
| `404` ya `500` response | Compare nahi hua |
| HTML, khaali ya 1 MB se bada response | Compare nahi hua, check ka result save hua |
| TiDB (temporary Docker container) | Saari 23 migrations aur 149 tests pass |

### Errors aur fixes

Koi error nahi aaya.

### Important files

| File | Kaam |
|---|---|
| `backend/schemas/models.py` | Dono models |
| `backend/schemas/services.py` | Naya version aur changes save karta hai |
| `backend/schemas/comparator.py` | `merge_schemas` |
| `backend/monitoring/services.py` | Response padhna aur schema save karna |
| `backend/tests/test_schema_changes.py` | Is step ke tests |

### Kya seekha

- **Sirf hash compare karna kaafi nahi tha:** `email` kabhi null aur kabhi text aaye to har baar naya version aur wahi warning banti. Merge ke baad `email` ko "string ya null" yaad rakhte hain, isliye warning ek hi baar aati hai.
- **Khaali list ke baad bhi change pakadna:** List beech mein khaali aayi aur phir bina `price` ke bhari, tab bhi `price` removed milta hai.
- **Savepoint:** Schema save karne mein error aaye to sirf wahi hissa wapas hota hai. Check ka result aur incident phir bhi save rehte hain.
- **Bahar ke response par bharosa nahi:** Koi API bahut bada ya bahut gehra JSON bhej sakti hai, isliye size aur gehrai ki limit hai.

---

## Week 3 Recap

### Kya-kya bana

| Kaam | Kahan hai |
|---|---|
| Dummy API | `dummy_api/app.py` |
| JSON se schema | `backend/schemas/extractor.py` |
| Compare, severity aur merge | `backend/schemas/comparator.py` |
| Version aur changes save karna | `backend/schemas/models.py`, `backend/schemas/services.py` |
| Changes API | `backend/endpoints/views.py`, `backend/schemas/serializers.py` |
| 149 automatic tests | `backend/tests/` |

### Ek schema change ka safar

1. Worker API call karta hai aur `CheckResult` save karta hai.
2. Response 2xx aur JSON ho to extractor uske field paths aur types nikaalta hai.
3. Naya schema purane ke saath merge hota hai aur uska hash banta hai.
4. Hash same ho to kuch save nahi hota.
5. Hash alag ho to naya `SchemaVersion` banta hai, aur comparator ke changes `SchemaChange` mein jaate hain.

### Week 3 ka check

| Check | Result |
|---|---|
| `price` hatane par "removed, breaking" save hota hai | Pass |
| Har rule ka test | Pass |
| Error response compare nahi hota | Pass |
| Migrations aur tests TiDB par | Pass (local TiDB) |

---

## Week 3 Interview Questions

### Schema nikaalna

**1. Status code `200` hai, phir bhi schema check kyun chahiye?**

API `200` dekar bhi ek field hata sakti hai ya uska type badal sakti hai. Usse frontend toot sakta hai. Uptime monitoring ye nahi pakadti.

**2. Extractor kya karta hai?**

JSON mein har field ka path aur type nikaalta hai, jaise `data.items[].price` ka `integer`. Values save nahi hoti, isliye sirf price badalne par koi change nahi banta.

**3. List ko kaise handle kiya?**

Saare items ek hi path `items[]` mein jud jaate hain. 100 items se 100 paths nahi bante. Items mein alag types hon to path ke saath saare types rakhte hain.

**4. Ek path ke saath types ki list kyun hai, ek type kyun nahi?**

Ek hi field kisi item mein number aur kisi mein null ho sakta hai. Dono sahi hain, isliye dono yaad rakhne padte hain.

### Compare karna

**5. Breaking, warning aur safe ka fark kya hai?**

Field hatna ya type badalna breaking hai, kyunki purana code toot sakta hai. Null aana ya integer ka decimal banna warning hai. Naya field safe hai, kyunki purana code use padhta hi nahi.

**6. Null aana breaking kyun nahi, warning kyun hai?**

Ek response dekhkar pata nahi chalta ki field optional hai ya API sach mein badli hai. Isliye user ko batate hain, lekin breaking nahi bolte.

**7. `items` khaali list aa jaaye to kya uske fields removed maane jaate hain?**

Nahi. Field tabhi removed hai jab uska parent abhi bhi object ho aur field usmein na ho. Khaali list mein field dikhta hi nahi.

**8. Field ka naam badal jaaye to kya dikhega?**

Do changes: purana naam removed (breaking) aur naya naam added (safe). System pakka nahi bol sakta ki ye rename hai.

### Save karna

**9. `schema_hash` kyun rakha?**

Hash se ek chhoti string compare karke pata chal jaata hai ki structure badla ya nahi. Same ho to naya version nahi banta. Hash banane se pehle keys sort hoti hain, isliye JSON mein keys ka order badalne se fark nahi padta.

**10. `merge_schemas` ki zaroorat kyun padi?**

Koi field kabhi null aur kabhi text aaye to bina merge ke har baar naya version aur warning banti. Merge se version mein ab tak dikhe saare types rehte hain. Removed field aur badla hua type merge mein nahi rakhte.

**11. Error page ko schema change kyun nahi maante?**

`500` ke response mein `{"error": "..."}` jaisa alag JSON aata hai. Use compare karte to saare fields removed dikhte. Wo outage hai, uske liye incident hai.

**12. Schema save karne mein error aaye to monitoring ka kya hota hai?**

Schema alag savepoint mein save hota hai. Error par sirf wahi wapas hota hai aur log mein likha jaata hai. Check ka result aur incident save rehte hain.

**13. Response par size aur gehrai ki limit kyun hai?**

Monitored API hamare control mein nahi hai. Bahut bada JSON server ki memory bhar sakta hai, aur free server par sirf 512 MB hai.

### Testing aur limits

**14. Comparator ko database se alag kyun rakha?**

Wo do dictionaries leta hai aur changes ki list deta hai. Isliye test likhna aasaan hai aur saare rules 1 second se kam mein test ho jaate hain.

**15. Is tareeke ki limit kya hai?**

Schema asli responses dekhkar banta hai, API ki documentation se nahi. List ke sirf kuch items mein aane wala optional field kabhi galti se removed dikh sakta hai. Behtar tareeka hoga ki kai responses dekhkar optional fields pehchaane jaayein.

---

## Step 12: ImpactMapping API aur affected modules

**Date:** 28 December 2026

### Kya kiya

| Method | URL | Kaam |
|---|---|---|
| GET, POST | `/api/endpoints/{id}/impacts/` | Module aur field ki mapping dekhna, nayi jodna |
| DELETE | `/api/endpoints/{id}/impacts/{impact_id}/` | Galat mapping hatana |

1. `ImpactMapping` model banaya: kaunsa module kaunsa field use karta hai.
2. `find_affected_modules` banaya, jo badle hue field se affected modules nikaalta hai.
3. `/changes/` API mein har change ke saath `affected_modules` joda.

DELETE wala URL shuru ke plan mein nahi tha. Uske bina galat mapping hatane ka koi tareeka nahi hota.

### Kyun kiya

Sirf "`data.price` hat gaya" jaankar developer ko khud dhoondhna padta ki app mein kya tootega. Ab module ka naam seedha milta hai.

### Commands

```bash
docker compose exec backend python manage.py makemigrations endpoints -n impactmapping
docker compose exec backend python manage.py migrate
docker compose restart worker beat
docker compose exec backend pytest -v
```

### Result

| Check | Result |
|---|---|
| Pytest | 169 tests, sab pass (20 naye) |
| Dummy API mein `price` ka type badla | Affected: Checkout page |
| Items se `qty` hataya, Cart poora `data.items` use karta hai | Affected: Cart |
| Naya field `discount` | Safe, koi module affected nahi |
| Galat path `data.items.price` | `400`, sahi format ke example ke saath |

### Errors aur fixes

Koi error nahi aaya.

### Important files

| File | Kaam |
|---|---|
| `backend/endpoints/models.py` | `ImpactMapping` model |
| `backend/schemas/impact.py` | Badle hue field se affected modules |
| `backend/endpoints/serializers.py` | Mapping ka data check karta hai |
| `backend/endpoints/views.py` | Impacts API |
| `backend/tests/test_impact.py` | Is step ke tests |

### Kya seekha

- **Match dono taraf:** Poora `data` hate to `data.price` wala module bhi toot sakta hai. Aur module poora `data.items` use kare to uske andar ka har change use affect karta hai.
- **Sirf `startswith` kaafi nahi:** `data.price_old` bhi `data.price` se shuru hota hai. Isliye uske baad `.` ya `[]` hona zaroori hai.
- **Galat path par turant error:** Galat path kabhi match nahi hota, aur user ko lagta ki sab theek hai. Isliye path ko ab tak dikhe schemas mein dhoondhte hain.
- **Affected modules save nahi hote:** Ye har baar mapping se nikaalte hain. Isliye baad mein jodi gayi mapping purane changes par bhi lagti hai.

---

## Step 13: Email alerts

**Date:** 28 December 2026

### Kya kiya

| Kab | Email |
|---|---|
| Incident khula | API is down, reason ke saath |
| Incident band hua | API is up again, kab se kab tak down thi |
| Breaking change mila | Har badla hua field aur uske affected modules |

1. `AlertLog` model banaya. Har email pehle yahan `pending` save hota hai.
2. Alag Celery task email bhejta hai. Fail ho to kul 5 baar tak try hota hai.
3. Mailpit joda, jo saare local emails pakad leta hai.
4. `django-anymail` joda. `BREVO_API_KEY` dete hi emails Brevo se jaayenge, code nahi badlega.
5. `run_due_checks` command bhi ab alerts bhejti hai.

`AlertLog` mein plan se zyada fields hain: `event_key`, `subject`, `message`, `attempts` aur `created_at`. Inse duplicate rukta hai aur dobara bhejna ho paata hai.

### Kyun kiya

User dashboard khola na ho tab bhi use turant pata chalna chahiye ki kya toota.

### Commands

```bash
docker compose up -d --build
docker compose exec backend python manage.py makemigrations alerts
docker compose exec backend python manage.py migrate
docker compose restart worker beat
docker compose exec backend pytest -v
```

Emails yahan dikhte hain: http://localhost:8025

### Result

| Check | Result |
|---|---|
| Pytest | 180 tests, sab pass (11 naye) |
| Dummy API mein `price` ka type badla | Ek hi email aaya, Checkout page ke naam ke saath |
| API 2 baar fail, phir theek | Ek down aur ek up again ka email |
| TiDB (temporary Docker container) | Saari 25 migrations aur 180 tests pass |
| Brevo se asli email | Test nahi hua, account Week 6 mein banega |

### Errors aur fixes

Koi error nahi aaya.

### Important files

| File | Kaam |
|---|---|
| `backend/alerts/models.py` | `AlertLog` model |
| `backend/alerts/services.py` | Alert save karna, email likhna aur bhejna |
| `backend/alerts/tasks.py` | Celery tasks |
| `backend/monitoring/services.py` | Incident aur breaking change par alert banata hai |
| `backend/config/settings.py` | Mailpit ya Brevo chunna |
| `docker-compose.yml` | `mailpit` service |
| `backend/tests/test_alerts.py` | Is step ke tests |

### Kya seekha

- **Pehle save, phir send:** Alert usi transaction mein save hota hai jisme incident. Email service band ho to bhi alert database mein rehta hai aur agle minute dobara try hota hai. Is tareeke ko outbox pattern kehte hain.
- **Duplicate kaise ruka:** `event_key` unique hai, jaise `down:5`. Ek incident ka down alert do baar ban hi nahi sakta.
- **Do workers ek hi email uthayein to:** `pending` se `sending` sirf ek hi kar paata hai, doosra ruk jaata hai.
- **Ek version, ek email:** 5 fields ek saath badlein to 5 emails nahi, ek email mein 5 lines aati hain.

### Limits

- Email bhejte hue worker band ho jaaye to wo alert `sending` par atka rehta hai aur dobara nahi jaata. Duplicate email se bachne ke liye ye chuna hai.
- Register karte waqt email verify nahi hota. Koi doosre ka email daal kar account bana sakta hai, aur alerts use jaayenge.

---

## Week 4 Recap

### Kya-kya bana

| Kaam | Kahan hai |
|---|---|
| Module aur field ki mapping | `backend/endpoints/models.py`, `backend/endpoints/views.py` |
| Affected modules nikaalna | `backend/schemas/impact.py` |
| Alerts save karna aur bhejna | `backend/alerts/` |
| Local email inbox | Mailpit, `docker-compose.yml` |
| 180 automatic tests | `backend/tests/` |

### Ek alert ka safar

1. Check mein breaking change mila.
2. Comparator ke changes se affected modules nikaale jaate hain.
3. `AlertLog` mein `pending` alert save hota hai, usi transaction mein jisme schema change.
4. Celery task alert ko `sending` karke email bhejta hai.
5. Email chala jaaye to `sent`, fail ho to wapas `pending`. 5 baar fail ho to `failed`.

### Week 4 ka check

| Check | Result |
|---|---|
| `price` ka type badalne par ek hi email, Checkout page ke naam ke saath | Pass |
| Down aur recovered ke emails | Pass |
| Same incident ka email dobara nahi jaata | Pass |
| Migrations aur tests TiDB par | Pass (local TiDB) |

---

## Week 4 Interview Questions

### Impact mapping

**1. Impact mapping kya hai?**

User batata hai ki uski app ka kaunsa module API ka kaunsa field use karta hai. Jaise Checkout page `data.price` use karta hai. Field badalne par system us module ka naam deta hai.

**2. Mapping apne aap kyun nahi banti?**

Uske liye user ka code padhna padta. Ye system sirf API ka response dekhta hai, isliye mapping user deta hai.

**3. Poora `data` object hat jaaye to `data.price` wale module ka kya hoga?**

Wo bhi affected dikhega. Match dono taraf hota hai: badla hua field mapping ka parent ho ya child, dono mein module affected hai.

**4. Sirf `startswith` se match kyun nahi kiya?**

`data.price_old` bhi `data.price` se shuru hota hai, lekin alag field hai. Isliye uske baad `.` ya `[]` hona zaroori hai.

**5. Safe change par affected module kyun nahi dikhta?**

Naya field purana code padhta hi nahi, isliye kuch toot nahi sakta.

### Alerts

**6. Email kab-kab jaata hai?**

API down hone par, wapas up hone par, aur breaking change par. Warning aur safe changes sirf changes API mein dikhte hain, warna bahut zyada emails aate.

**7. Email check ke andar hi kyun nahi bhejte?**

Email service slow ya band ho sakti hai. Tab check bhi atak jaata. Isliye check sirf alert save karta hai aur alag task bhejta hai.

**8. Outbox pattern kya hai?**

Message ko pehle usi database transaction mein save karte hain jisme asli data hai, aur baad mein bhejte hain. Isse aisa nahi hota ki incident save ho gaya par alert kho gaya.

**9. Ek hi alert do baar kaise nahi jaata?**

Do jagah roka hai. `event_key` unique hai, isliye ek event ka ek hi row banta hai. Bhejte waqt `pending` se `sending` ek hi task kar paata hai.

**10. Email bhejna fail ho to kya hota hai?**

Alert wapas `pending` hota hai aur Beat agle minute dobara try karata hai. 5 baar fail hone par status `failed` ho jaata hai aur error log mein rehta hai.

**11. Ek response mein 5 fields badlein to kitne emails jaate hain?**

Ek. Ek schema version ke saare breaking changes ek hi email mein aate hain, har field ke saath uske modules.

### Email setup

**12. Mailpit kya hai?**

Ek nakli mail server aur inbox, sirf development ke liye. Emails wahin ruk jaate hain, isliye galti se kisi asli insaan ko test email nahi jaata.

**13. `django-anymail` kyun use kiya?**

Render ke free plan par SMTP ports band hain, isliye Brevo ki HTTP API chahiye. Anymail se Django ka `send_mail` same rehta hai, sirf settings badalti hain.

**14. Tests asli email kyun nahi bhejte?**

Test ke dauraan emails server par nahi jaate, `mail.outbox` naam ki list mein jama hote hain. Test usi list se subject, body aur receiver check karta hai.

**15. Alerts mein aage kya sudhaaroge?**

Email verification, user ki pasand ke alert types, Slack jaise doosre channels, aur `sending` par atke alerts ko dobara uthana.

---

## Step 14: React mein login, register aur token refresh

**Date:** 28 December 2026

### Kya kiya

| Screen | URL | Kaam |
|---|---|---|
| Login | `/login` | Email aur password se login |
| Register | `/register` | Naya account, phir apne aap login |
| Dashboard | `/` | Abhi sirf endpoints ki ginti, poora Step 16 mein banega |

1. Vite ka default page hataya.
2. Axios client banaya, jo har request mein token lagata hai.
3. Access token expire ho to client khud naya token lekar request dobara bhejta hai.
4. Bina login ke koi page khole to login par bhejta hai, aur login ke baad usi page par wapas laata hai.
5. Navbar banaya, jo mobile par menu button ban jaata hai.

### Kyun kiya

Baaki saari screens ko logged-in user aur token chahiye. Ye base ek baar sahi ban jaaye to har screen mein dobara nahi likhna padta.

### Commands

```bash
cd frontend
npm install
npm run dev
npm run lint
npm run build
```

Phir http://localhost:5173 kholo. Backend bhi chalna chahiye.

### Result

Ye checks asli browser (Edge) mein automatic script se chalaye.

| Check | Result |
|---|---|
| Bina login dashboard kholna | Login page par bheja |
| Galat password, kamzor password | Sahi error message dikha |
| Register, page reload, logout | Pass |
| Expired access token | Apne aap refresh hua, 2 requests par sirf 1 refresh call |
| Dono tokens kharab | Login page par bheja |
| Server band | Message dikha, logout nahi hua |
| 360px mobile width | Menu khulta hai, sideways scroll nahi |
| Lint aur production build | Pass |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| Lint warning: ek file se component aur hook dono export ho rahe the | `useAuth` ko alag file mein rakha |
| Code padhte waqt mila: refresh par server ka `500` aata to user logout ho jaata | Ab sirf `400` ya `401` par logout hota hai |

### Important files

| File | Kaam |
|---|---|
| `frontend/src/api/client.js` | Axios client aur token refresh |
| `frontend/src/api/tokens.js` | Tokens save karna aur hatana |
| `frontend/src/api/errors.js` | Django ke errors ko form ke liye badalta hai |
| `frontend/src/context/AuthContext.jsx` | Login, register aur logout |
| `frontend/src/components/RouteGuards.jsx` | Kaunsa page kis user ke liye hai |
| `frontend/src/components/AuthForm.jsx` | Login aur register ka common form |
| `frontend/src/App.jsx` | Saare routes |

### Kya seekha

- **Interceptor:** Axios har request aur response ko isse guzaarta hai. Token lagana aur refresh karna ek hi jagah likha hai.
- **Ek hi refresh:** Kai requests ko ek saath `401` mile to sab ek hi refresh ka wait karti hain.
- **Context:** Logged-in user Navbar aur routes dono ko chahiye. Context se har component mein props bhejne nahi padte.
- **Protected route security nahi hai:** Browser ka code user badal sakta hai. Asli suraksha API mein hai, jo bina token `401` deti hai.
- **localStorage ka nuksaan:** Page mein koi galat script chal jaaye (XSS) to token padh sakti hai. `httpOnly` cookie zyada safe hai, lekin usmein CSRF ka bhi dhyan rakhna padta hai. Isliye access token sirf 30 minute ka hai.

---

## Step 15: Endpoints ki list, form aur detail page

**Date:** 28 December 2026

### Kya kiya

| Screen | URL | Kaam |
|---|---|---|
| Endpoints | `/endpoints` | List, status badge, edit, pause, delete |
| Add endpoint | `/endpoints/new` | Naya endpoint, headers ke saath |
| Edit endpoint | `/endpoints/{id}/edit` | Badlaav karna |
| Endpoint detail | `/endpoints/{id}` | "Check now", impact mapping, check history |

1. Backend ki endpoints API mein `status` aur `last_checked_at` jode.
2. `useApi` hook banaya, jo data laana, loading, error aur auto refresh sambhalta hai.
3. List, check history aur status har 30 second mein apne aap refresh hote hain.

Status ka matlab:

| Status | Kab |
|---|---|
| Up | Aakhri check pass |
| Last check failed | Aakhri check fail, lekin abhi incident nahi khula |
| Down | Incident khula hai |
| Paused | User ne checks roke hain |
| Not checked yet | Abhi koi check nahi hua |

### Kyun kiya

Ab tak sab kuch Postman se hota tha. Ab user browser se hi API jod sakta hai aur uski haalat dekh sakta hai.

### Commands

```bash
docker compose exec backend pytest -v
cd frontend
npm run dev
npm run lint
npm run build
```

### Result

| Check | Result |
|---|---|
| Pytest | 183 tests, sab pass (3 naye) |
| Browser (Edge) mein automatic flow | 20 checks, sab pass |
| Private URL, galat header, galat mapping path | Sahi jagah error dikha |
| Edit karne par saved header | Value bani rahi |
| Server se connection toota | Error dikha, "Try again" se wapas chala |
| 360px mobile width | Page sideways scroll nahi hota |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| Mobile par lambe error se history ki rows bahut unchi ho rahi thi | Error ko ek line mein rakha, table apne andar scroll hoti hai |
| History ki 50 rows ke neeche impact mapping chhup rahi thi | Mapping ko history ke upar rakha |

### Important files

| File | Kaam |
|---|---|
| `backend/endpoints/views.py` | Status ka data ek hi query mein laata hai |
| `backend/endpoints/serializers.py` | Status tay karta hai |
| `frontend/src/hooks/useApi.js` | Data laane wala common hook |
| `frontend/src/pages/Endpoints.jsx` | List |
| `frontend/src/pages/EndpointDetail.jsx` | Detail page |
| `frontend/src/components/EndpointForm.jsx` | Add aur edit ka common form |
| `frontend/src/components/ImpactMappings.jsx` | Mapping jodna aur hatana |
| `frontend/src/components/CheckHistory.jsx` | History aur pages |

### Kya seekha

- **N+1 query problem:** Har endpoint ka status alag query se laate to 50 endpoints par 50 se zyada queries lagti. `Subquery` aur `Exists` se sab ek hi query mein aata hai, aur iska test bhi hai.
- **Custom hook:** Loading aur error ka code har page mein dobara likhne ki jagah `useApi` mein ek baar likha.
- **Purana response ignore karna:** User jaldi se page 2 par jaaye aur page 1 ka response baad mein aaye, to use chhod dete hain. Warna galat data dikhta.
- **Refresh fail hone par data na hatana:** Auto refresh fail ho to purana data dikhta rehta hai, upar error aata hai.
- **Header ki value form mein nahi aati:** API sirf header ka naam deti hai. Isliye edit form mein ya to purane headers rakho, ya sab naye daalo.

---

## Step 16: Dashboard, summary API aur charts

**Date:** 28 December 2026

### Kya kiya

| Method | URL | Kaam |
|---|---|---|
| GET | `/api/analytics/summary/` | Saare endpoints ke pichhle 24 ghante ke numbers |
| GET | `/api/analytics/summary/?endpoint={id}` | Sirf ek endpoint ke numbers |

1. Dashboard par 4 numbers: total endpoints, abhi kitne down, uptime, average response time.
2. Do charts: har ghante ka average response time, aur har ghante ke passed aur failed checks.
3. Aakhri 5 breaking changes, affected modules ke saath.
4. Endpoint detail page par bhi wahi charts, sirf us endpoint ke.

### Kyun kiya

User ko ek nazar mein dikhna chahiye ki sab theek hai ya nahi, bina har endpoint khole.

### Commands

```bash
docker compose exec backend pytest -v tests/test_analytics.py
cd frontend
npm run dev
npm run lint
npm run build
```

### Result

| Check | Result |
|---|---|
| Pytest | 190 tests, sab pass (7 naye) |
| Naye SQL ke tests TiDB par | Pass (local TiDB) |
| Browser (Edge) mein dashboard, tooltip, table aur detail page | Pass |
| 360px mobile width | Page sideways scroll nahi hota |
| Lint aur production build | Pass |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| Recharts ki wajah se JavaScript file 794 kB ki ho gayi | Charts ko lazy load kiya. Ab login page ko sirf 343 kB wali file chahiye |

### Important files

| File | Kaam |
|---|---|
| `backend/analytics/views.py` | Summary API |
| `frontend/src/pages/Dashboard.jsx` | Dashboard |
| `frontend/src/components/HourlyCharts.jsx` | Dono charts |
| `frontend/src/components/EndpointStats.jsx` | Ek endpoint ke numbers aur charts |
| `backend/tests/test_analytics.py` | Summary API ke tests |

### Kya seekha

- **Ginti database mein:** `Count`, `Avg` aur `TruncHour` se database hi hisaab karta hai. Hazaaron rows Python mein laane se ye bahut tez hai.
- **Khaali ghante bhi bhejna:** Jis ghante mein check nahi hua, uske liye bhi ek item jaata hai. Warna chart us gap ko chhupa deta aur time galat dikhta.
- **Uptime % ka chart kyun nahi:** 0% ka bar dikhta hi nahi, yaani poora outage khaali jagah jaisa lagta. Passed aur failed checks ke chart mein outage laal dikhta hai.
- **Timeout average mein nahi:** Jis check mein response aaya hi nahi, uska response time khaali rehta hai aur average mein nahi ginta.
- **Lazy loading:** Badi library tabhi download hoti hai jab chart wala page khulta hai.

---

## Step 17: Changes aur Incidents ki screens

**Date:** 28 December 2026

### Kya kiya

| Screen | URL | Kaam |
|---|---|---|
| Changes | `/changes` | Purana aur naya type, severity, affected modules |
| Incidents | `/incidents` | API kab down hui, kitni der aur kyun |

| Method | URL | Kaam |
|---|---|---|
| GET | `/api/changes/` | Saare endpoints ke changes, `?endpoint=` aur `?severity=` filter ke saath |

`/api/changes/` shuru ke plan mein nahi tha. Uske bina Changes screen ko har endpoint ke liye alag request bhejni padti.

### Kyun kiya

Dashboard sirf aakhri 5 breaking changes dikhata hai. Poori history dekhne aur filter karne ke liye alag screens chahiye.

### Commands

```bash
docker compose exec backend pytest -v
docker compose restart worker beat
cd frontend
npm run dev
npm run lint
npm run build
```

### Result

| Check | Result |
|---|---|
| Pytest | 191 tests, sab pass (1 naya) |
| Register, endpoint, mapping, `price` hatana, Changes mein dekhna | Poora flow browser (Edge) mein pass |
| Dummy API down, phir theek | Incident khula, phir resolved dikha |
| Emails | Down, up again aur breaking change ke emails Mailpit mein aaye |
| 360px mobile width | Page sideways scroll nahi hota |
| Lint aur production build | Pass |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| Browser test ek baar ruka: `ERR_EMPTY_RESPONSE` | Django code change ke baad khud reload ho raha tha. Reload ke baad test pass hua |

### Important files

| File | Kaam |
|---|---|
| `backend/schemas/views.py` | Saare changes ki API |
| `backend/schemas/models.py` | `with_details`, jo zaroori data kam queries mein laata hai |
| `frontend/src/pages/Changes.jsx` | Changes screen aur filters |
| `frontend/src/pages/Incidents.jsx` | Incidents screen |
| `frontend/src/format.js` | Time aur duration dikhana |

### Kya seekha

- **Filter URL mein rakhna:** Filter `/changes?severity=breaking` jaise URL mein hai. Page reload ho ya link kisi ko bhejein, filter bana rehta hai.
- **`select_related` aur `prefetch_related`:** Pehla join se ek hi query mein data laata hai. Doosra "ek ke kai" wale data ke liye ek alag query karta hai. Dono se N+1 problem nahi hoti.
- **Naya field hatna bhi breaking hai:** Dummy API reset karne par `discount` hata, to ek aur breaking email aaya. Ye sahi hai, kyunki beech mein koi module us field ko use karne laga ho sakta hai.

---

## Week 5 Recap

### Kya-kya bana

| Kaam | Kahan hai |
|---|---|
| Axios client aur token refresh | `frontend/src/api/` |
| Login ki jaankari | `frontend/src/context/` |
| Data laane wala hook | `frontend/src/hooks/useApi.js` |
| Common components | `frontend/src/components/` |
| Saari screens | `frontend/src/pages/` |
| Dashboard ke numbers | `backend/analytics/views.py` |
| 191 backend tests | `backend/tests/` |

### Ek screen ka safar

1. User `/changes` kholta hai. `ProtectedRoute` dekhta hai ki login hai ya nahi.
2. `useApi` hook API ko request bhejta hai, aur tab tak "Loading…" dikhta hai.
3. Axios request mein access token lagata hai.
4. Token expire ho to client naya token lekar request dobara bhejta hai.
5. Data aane par list dikhti hai. Khaali ho to empty message, error ho to "Try again" button.

### Week 5 ka check

| Check | Result |
|---|---|
| Register se breaking change tak poora flow browser mein | Pass |
| Loading, empty aur error states | Pass |
| Mobile layout (360px) | Pass |

Frontend ke automatic tests project mein nahi hain. Browser checks ek temporary script se kiye gaye.

---

## Week 5 Interview Questions

### React

**1. `useState` aur `useEffect` ka kya kaam hai?**

`useState` component ka data yaad rakhta hai, aur badalne par screen dobara banti hai. `useEffect` screen banne ke baad bahar ka kaam karta hai, jaise API se data laana.

**2. Custom hook kya hai, aur `useApi` kyun banaya?**

Custom hook ek function hai jo doosre hooks use karta hai. Har page ko data, loading, error aur refresh chahiye tha, isliye ye code ek baar `useApi` mein likha.

**3. Context kab use karte hain?**

Jab ek hi data kai components ko chahiye. Logged-in user Navbar aur routes dono ko chahiye, isliye `AuthContext` banaya. Redux ki zaroorat nahi padi, kyunki common data bahut kam hai.

**4. `useEffect` mein cleanup kyun lagaya?**

User page 1 se page 2 par jaaye aur page 1 ka response baad mein aaye, to galat data dikh sakta hai. Cleanup purani request ko "ab zaroori nahi" mark karta hai. Auto refresh ka timer bhi cleanup mein band hota hai.

**5. List mein `key` kyun chahiye?**

React `key` se pehchaanta hai ki kaunsa item naya hai, badla hai ya hata hai. Database ki `id` achhi key hai, kyunki wo badalti nahi.

### Login

**6. Access token expire hone par kya hota hai?**

API `401` deti hai. Axios interceptor refresh token se naya access token leta hai aur wahi request dobara bhejta hai. User ko kuch pata nahi chalta.

**7. 5 requests ko ek saath `401` mile to?**

Pehli request refresh shuru karti hai, baaki usi promise ka wait karti hain. Isliye refresh ek hi baar hota hai.

**8. Token localStorage mein rakhna safe hai?**

Poori tarah nahi. XSS ho jaaye to script token padh sakti hai. React text ko escape karta hai aur access token 30 minute ka hai, isse khatra kam hota hai. Zyada safe tareeka `httpOnly` cookie hai.

**9. Protected route hai, to API mein login check kyun?**

Browser ka code user ke haath mein hai, wo use badal sakta hai. Protected route sirf achha anubhav deta hai. Data ki suraksha API karti hai.

**10. CORS kya hai?**

Browser ek website ko doosre origin ki API ka response padhne se rokta hai, jab tak wo API allow na kare. Frontend `5173` par aur backend `8000` par hai, isliye Django mein `localhost:5173` allow kiya.

### Data aur performance

**11. N+1 query problem kya hai aur kaise roki?**

Ek query se list aati hai, phir har item ke liye alag query chalti hai. Endpoints ki list mein `Subquery` aur `Exists` lagaya, changes mein `select_related` aur `prefetch_related`. Queries ki ginti ke tests bhi hain.

**12. Dashboard ke numbers backend mein kyun nikaale?**

Ek din mein hazaaron check results ho sakte hain. Sab browser ko bhejna slow hota. Database `Count` aur `Avg` jaldi karta hai aur sirf 24 ghante ke numbers bhejta hai.

**13. Lazy loading kahan use ki?**

Recharts badi library hai. Use `React.lazy` se alag file mein rakha, isliye wo tabhi download hoti hai jab chart wala page khulta hai.

**14. Filter ko URL mein kyun rakha?**

Reload karne par filter bana rehta hai, back button kaam karta hai, aur endpoint page se seedha filtered link de sakte hain.

**15. Screen par naya data kaise aata hai?**

`useApi` har 30 second mein dobara request karta hai, aur tab chhupa ho to nahi karta. WebSocket se turant aata, lekin yahan checks minute mein ek baar hote hain, isliye polling kaafi aur simple hai.

---

## Step 18: Free limits check aur production settings

**Date:** 28 December 2026

### Kya kiya

1. Free plans ki limits official pages par dobara check ki.
2. Live site ki settings banayi, jo `DJANGO_DEBUG=False` hone par lagti hain.
3. `start.sh` banaya, jo migrations, Celery worker, Beat aur web server ek hi container mein chalata hai.
4. Login aur register par limit lagayi: ek IP se 1 minute mein 20 requests.
5. Ek user ke 20 endpoints ki limit lagayi.
6. Computer par live site jaisa container chalakar poora flow test kiya.

### Free plans ki limits (28 December 2026)

| Service | Limit |
|---|---|
| Render web service | 512 MB RAM, 0.1 CPU, mahine mein 750 ghante |
| Render, khaali rehne par | 15 minute baad so jaati hai, jaagne mein lagbhag 1 minute |
| Render, baaki | Shell nahi milta, SMTP ports band, mahine mein 5 GB outgoing data |
| Render Key Value | 25 MB, 50 connections, restart par data chala jaata hai |
| TiDB Cloud Starter | 5 GiB row storage aur 5 crore Request Units har mahine, card nahi chahiye |
| Brevo | Roz 300 emails |
| GitHub Actions schedule | Public repo mein 60 din activity na ho to band ho jaata hai |

Sources: [Render free](https://render.com/docs/free), [Render pricing](https://render.com/pricing), [TiDB Cloud plans](https://docs.pingcap.com/tidbcloud/select-cluster-tier/), [TiDB Cloud SSL](https://docs.pingcap.com/tidbcloud/secure-connections-to-serverless-clusters/), [Brevo free plan](https://help.brevo.com/hc/en-us/articles/208580669), [GitHub Actions](https://docs.github.com/actions/managing-workflow-runs/disabling-and-enabling-a-workflow)

### Kyun kiya

Development settings live site par khatarnaak hain. Jaise `DEBUG=True` error page par andar ki jaankari dikhata hai. Aur galti computer par pakadna, live site par pakadne se aasaan hai.

### Commands

```bash
docker compose up -d --build
docker compose exec backend pytest -v tests/test_production.py
```

### Result

| Check | Result |
|---|---|
| Pytest | 195 tests, sab pass (4 naye) |
| Ek container mein web, worker aur Beat | Chale, sabse zyada 226 MB RAM lagi (512 MB mein se) |
| Automatic check production settings ke saath | Pass |
| Database SSL | Sahi certificate chala, galat certificate aur galat hostname block hue |
| CORS | Sirf frontend ka URL allow, doosra nahi |
| Admin page aur dummy API | Dono live settings mein band |
| 20 se zyada login ek minute mein | `429` |

Ye test local container par hua hai. Asli Render aur TiDB Cloud par test Step 19 mein hoga.

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| Test script ko `406` mila | Script sirf HTML maang rahi thi, live API sirf JSON deti hai. Script theek ki |

### Important files

| File | Kaam |
|---|---|
| `backend/start.sh` | Live site par sab kuch start karta hai |
| `backend/config/settings.py` | SSL, CORS, logs aur security settings |
| `backend/Dockerfile` | Image ab `start.sh` chalati hai |
| `docker-compose.yml` | Computer par pehle ki tarah `runserver` |
| `.gitattributes` | `.sh` files mein Linux wali line endings |
| `backend/tests/test_production.py` | Limits aur live settings ke tests |

### Kya seekha

- **`runserver` live site par kyun nahi:** Wo sirf development ke liye bana hai. `gunicorn` asli web server hai.
- **`VERIFY_IDENTITY`:** Sirf encryption kaafi nahi. Ye bhi dekhna padta hai ki saamne wala server asli hai, isliye certificate aur hostname dono check hote hain.
- **Same image, alag settings:** Computer aur live site par code same hai. Fark sirf environment variables ka hai.
- **CORS list:** Live site par sirf hamara frontend API ka response padh sakta hai.
- **Rate limit kyun:** Koi script hazaaron passwords try na kar sake. Ginti server ki memory mein hai, isliye restart par zero ho jaati hai, aur header badalkar isse bacha ja sakta hai. Ye pehli deewar hai, poori suraksha nahi.

---

## Step 19: Live deploy

**Date:** 28 December 2026

**Live site:** https://api-impact-monitor.onrender.com

### Kya kiya

1. `render.yaml` blueprint se backend, Redis aur React site Render par banayi.
2. Database TiDB Cloud par aur emails Brevo par jode.
3. Live site par poora flow browser mein check kiya.
4. Alert email mein text ke saath HTML version joda.

### Result

| Check | Result |
|---|---|
| Register, login aur endpoint jodna | Pass |
| Private URL | Block hua |
| Automatic check | Worker ne 60 second ke andar kiya |
| Breaking change | `title` hatne par "Todo page" ke saath dikha |
| Brevo se asli email | Pehle 2 baar bounce hua, baad mein Gmail par pahuncha |
| Pytest | 196 tests, sab pass (1 naya) |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| Live API `400` de rahi thi | Django ab live hostname Render ke `RENDER_EXTERNAL_HOSTNAME` se leta hai |
| Gmail ne email lautaya: `550-5.7.26`, DMARC | Baad mein wahi email pahunch gaya. Pakki wajah pata nahi chali, Brevo ki temporary dikkat ho sakti hai |

### Kya seekha

- **DMARC:** Gmail check karta hai ki email sach mein usi domain se aaya hai. Hamara sender Gmail address hai, isliye Brevo apna `brevosend.com` address lagata hai. Apna domain verify karna zyada bharosemand hai.
- **`sent` ka matlab `delivered` nahi:** `AlertLog` mein `sent` ka matlab hai ki Brevo ne email le liya. Baad mein bounce ho to app ko pata nahi chalta. Iske liye Brevo ka webhook chahiye, jo abhi nahi bana hai.

---

## Step 20: GitHub Actions se scheduled checks

**Date:** 29 December 2026

### Kya kiya

1. Ek workflow banaya, jo har 30 minute mein `run_due_checks` chalata hai. Ise button se bhi chala sakte hain.
2. Database, encryption aur Brevo ki values GitHub ke Repository secrets mein rakhi.
3. Workflow pehle dekhta hai ki saare secrets set hain, phir live site wali Docker image banakar command chalata hai.

### Kyun kiya

Render ka free server 15 minute khaali rehne par so jaata hai, aur uske saath Celery bhi ruk jaata hai. GitHub Actions bahar se seedha TiDB Cloud se judta hai, isliye server soya ho tab bhi checks ho sakte hain.

### Result

| Check | Result |
|---|---|
| Local test, Redis ke bina | Check hua aur result save hua |
| Turant dobara chalaya | Same endpoint dobara check nahi hua |
| Secrets ke bina run | Pehle step par ruka aur gayab secrets ke naam bataye |
| GitHub par button se run | Pass, 1 minute 10 second |
| Schedule se apne aap run | Abhi dekhna baaki hai |

### Errors aur fixes

| Problem | Kya kiya |
|---|---|
| Pehla run fail: 6 secrets nahi mile | Repository secrets mein sahi naam se jode, phir run pass hua |

### Important files

| File | Kaam |
|---|---|
| `.github/workflows/scheduled-checks.yml` | Schedule, secrets ki jaanch aur command |
| `backend/monitoring/management/commands/run_due_checks.py` | Celery ke bina checks aur alerts chalata hai |

### Kya seekha

- **Do jagah se checks, phir bhi duplicate nahi:** Check se pehle `next_check_at` aage badh jaata hai. Celery aur GitHub ek saath aayein to bhi ek hi use badal paata hai.
- **Public repo ke logs public hote hain:** Isliye error mein aane wale email address log mein chhupaye jaate hain.
- **Fail saaf dikhna chahiye:** Secret na ho to run shuru mein hi ruk jaata hai, warna galat settings se alerts kharab ho sakte the.

### Limitations

- GitHub ka schedule late ho sakta hai. Server soya ho to 5 minute wala endpoint bhi lagbhag 30 minute mein check hota hai.
- Public repo mein 60 din activity na ho to GitHub schedule band kar deta hai.

---

## Step 21: README aur screenshots

**Date:** 29 December 2026

### Kya kiya

1. README dobara likha: problem, features, architecture diagram, design decisions, setup aur limits.
2. Dashboard, changes, endpoint, incidents aur mobile ke 5 screenshots liye.
3. Temporary demo account se screenshots liye aur baad mein use hata diya.

### Kyun kiya

Recruiter code se pehle README dekhta hai. Use 1 minute mein samajh aana chahiye ki project kya karta hai aur kyun kaam ka hai.

### Result

| Check | Result |
|---|---|
| README ka breaking change demo | Dummy API par chalaya, change pakda gaya |
| Architecture diagram | Mermaid mein sahi bana |
| Screenshots | Kisi asli user ka email nahi dikhta |

Screenshots mein 24 ghante ki purani history sample data hai. Schema changes aur Payments API ka incident asli check code se aaye. README mein bhi likha hai ki data sample hai.

### Important files

| File | Kaam |
|---|---|
| `README.md` | Project ka parichay aur setup |
| `docs/screenshots/` | README ki images |

---

## Step 22: Demo video

**Date:** 29 December 2026

### Kya kiya

1. 2-3 minute ke video ka script `docs/DEMO_SCRIPT.md` mein likha.
2. Script ke app wale steps aur teeno commands browser aur PowerShell mein chalakar dekhe.

### Result

| Check | Result |
|---|---|
| `price` number se text | Breaking, "Checkout page" ke naam ke saath |
| API down, phir theek | Incident khula, phir resolved |
| Emails | Teeno Mailpit mein aaye |
| Video record karna aur README mein link | Baaki |

---

## Week 6 Recap

### Kya-kya bana

| Kaam | Kahan hai |
|---|---|
| Live site ki settings | `backend/config/settings.py` |
| Ek container mein web, worker aur Beat | `backend/start.sh` |
| Render ka setup | `render.yaml` |
| Site soyi ho tab checks | `.github/workflows/scheduled-checks.yml` |
| README aur screenshots | `README.md`, `docs/screenshots/` |
| Demo ka script | `docs/DEMO_SCRIPT.md` |

### Week 6 ka check

| Check | Result |
|---|---|
| Live site par register se breaking change tak | Pass |
| Gmail par asli alert email | Pass, pehle 2 baar bounce hua tha |
| GitHub Actions, button se | Pass |
| GitHub Actions, schedule se | Dekhna baaki |
| Demo video | Baaki |

---

## Week 6 Interview Questions

**1. Free hosting par Celery kaise chalaya?**

Render ke free plan mein background worker nahi milta. Isliye `start.sh` ek hi container mein web server, Celery worker aur Beat chalata hai. Bade project mein teeno alag services honge, taaki ek ke band hone se doosre par asar na pade.

**2. Server so jaaye to monitoring kaise chalti hai?**

GitHub Actions har 30 minute mein `run_due_checks` chalata hai, jo Celery ke bina kaam karta hai aur seedha database se judta hai. Schedule late ho sakta hai, isliye ye backup hai, exact timing ki guarantee nahi.

**3. Celery aur GitHub Actions ek saath chalein to double check kyun nahi hota?**

Check se pehle `next_check_at` ko ek `UPDATE` se aage badhate hain, jiski shart hai ki time abhi bhi due ho. Database ek hi ko row badalne deta hai. Doosre ko 0 rows milti hain, to wo us endpoint ko chhod deta hai.

**4. Passwords aur API keys kahan rakhi hain?**

Render ke environment variables aur GitHub ke secrets mein, code mein kabhi nahi. Repo public hai, isliye workflow error logs mein email address bhi chhupata hai.

**5. Email `sent` dikhe par user ko na mile, to kya hua hoga?**

`sent` ka matlab hai ki Brevo ne email le liya. Uske baad bhi Gmail use lauta sakta hai. Mere saath DMARC ki wajah se yahi hua tha, jo Brevo ke logs se pata chala. Sudhaar ke liye Brevo ka webhook jodna hoga aur apna domain verify karna hoga.
