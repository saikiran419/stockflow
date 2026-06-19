# StockFlow

StockFlow is a clean, professional inventory and order management system for products, customers, orders, and stock tracking.

It uses:

- React for the frontend
- FastAPI for the backend
- PostgreSQL for the database
- Docker and Docker Compose for containerized development and deployment

## 1. Project Theme

StockFlow is designed like a modern business admin panel.

### Visual Theme

- Primary color: `#1E3A5F` for sidebar, headers, and structure
- Accent color: `#2563EB` for buttons, links, and active states
- Background: `#F9FAFB` for a clean content area
- Success: `#0D9488` for stock OK and successful actions
- Warning: `#D97706` for low stock alerts
- Font: `Inter` or `system-ui`
- Layout: sidebar plus card grid dashboard

## 2. What You Have to Implement

### Frontend

Build the React UI so it can:

- Show the dashboard summary
- Create, view, update, and delete products
- Create, view, and delete customers
- Create, view, and cancel orders
- Show low stock alerts
- Communicate with the backend API

### Backend

Build the FastAPI server so it can:

- Validate all incoming data
- Enforce unique SKU and unique customer email
- Prevent negative stock
- Reject orders when inventory is not enough
- Reduce stock automatically when orders are created
- Calculate order totals automatically
- Return clear error messages and proper HTTP status codes

### Database

Use PostgreSQL to store:

- Products
- Customers
- Orders
- Order items
- Inventory quantities

### Docker

Containerize the full stack so you can run:

- Frontend container
- Backend container
- PostgreSQL container

## 3. Project Structure

```text
project.123/
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── core/
│       │   ├── config.py
│       │   └── database.py
│       ├── crud.py
│       ├── main.py
│       ├── models.py
│       └── schemas.py
├── frontend/
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── vercel.json
│   └── src/
│       ├── App.jsx
│       ├── api.js
│       ├── main.jsx
│       └── styles.css
├── .env.example
├── .dockerignore
├── docker-compose.yml
├── README.md
└── render.yaml
```

## 4. How It Works

Think of the app in 3 layers:

### Layer 1 - Frontend

The React app is what the user sees in the browser. It shows products, customers, orders, and dashboard totals.

### Layer 2 - Backend

The FastAPI server receives requests from the frontend, validates data, checks stock, calculates totals, saves records, and returns responses.

### Layer 3 - Database

PostgreSQL stores all permanent data. Products, customers, orders, and inventory remain safe even after restart.

### Order Flow

1. The user opens the Orders section.
2. The user selects a customer and one or more products.
3. The frontend sends `POST /orders` to the backend.
4. The backend checks whether stock is enough.
5. The backend calculates the total automatically.
6. The backend saves the order and reduces inventory.
7. The frontend shows a success message.

## 5. Business Rules

StockFlow must always enforce these rules:

- Product SKU must be unique
- Customer email must be unique
- Product quantity cannot go negative
- Orders cannot be placed if inventory is insufficient
- Creating an order automatically reduces available stock
- Total order amount is always calculated by the backend
- All API requests must be validated before saving
- Errors must be clear and helpful

## 6. What the Backend APIs Should Do

### Products

- `POST /products`
- `GET /products`
- `GET /products/{id}`
- `PUT /products/{id}`
- `DELETE /products/{id}`

### Customers

- `POST /customers`
- `GET /customers`
- `GET /customers/{id}`
- `DELETE /customers/{id}`

### Orders

- `POST /orders`
- `GET /orders`
- `GET /orders/{id}`
- `DELETE /orders/{id}`

### Dashboard

- `GET /dashboard/summary`

## 7. Docker

Docker runs everything with one command.

### Services

| Service | Port | What it runs |
| --- | --- | --- |
| frontend | 3000 | React app served by Nginx |
| backend | 8000 | FastAPI application |
| db | 5432 | PostgreSQL database |

### Start Everything

```bash
docker compose up --build
```

### Stop Everything

```bash
docker compose down
```

## 8. Step-by-Step Terminal Commands

### Step 1: Go to the project root

```bash
cd /Users/v.saikiranreddy/project.123
```

### Step 2: Create the environment file

```bash
cp .env.example .env
```

### Step 3: Run the full stack with Docker

```bash
docker compose up --build
```

### Step 4: Open the app in the browser

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs

### Step 5: Run the backend alone for local development

If Docker is already using port 8000, run the manual backend on another port:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Step 6: Run the frontend alone for local development

```bash
cd frontend
npm install
npm run dev
```

### Step 7: Build the frontend for production

```bash
cd frontend
npm run build
```

## 9. Deployment

### Frontend

Deploy the React app on:

- Vercel
- Netlify

### Backend

Deploy the FastAPI app on:

- Render
- Railway
- Fly.io

### Docker Image Registry

You can push the backend image to Docker Hub for submission.

## 10. Environment Variables

Use these values from `.env.example`:

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_PORT`
- `DATABASE_URL`
- `CORS_ORIGINS`
- `LOW_STOCK_THRESHOLD`
- `VITE_API_BASE_URL`

## 11. Notes

- PostgreSQL uses a named volume for persistence.
- The backend creates the database tables on startup.
- The frontend uses a custom StockFlow dashboard style.
- The project is already wired for containerized local development.

## 12. Submission Checklist

You will submit:

- GitHub repository link
- Docker Hub image link for the backend
- Live frontend URL
- Live backend API URL
