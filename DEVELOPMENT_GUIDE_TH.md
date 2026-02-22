# คู่มือการพัฒนา Full Stack FastAPI Template (Step-by-Step)

เอกสารนี้สรุปขั้นตอนการพัฒนาเพิ่มเติมสำหรับโปรเจกต์นี้ โดยแบ่งเป็นส่วน **Backend** และ **Frontend**

---

## 1. ภาพรวมโปรเจกต์ (Overview)

*   **Backend**: FastAPI (Python), SQLModel (ORM), PostgreSQL (Database), Alembic (Migrations)
*   **Frontend**: React, TypeScript, Vite, TanStack Router, TanStack Query, Tailwind CSS
*   **Database**: PostgreSQL

---

## 2. การพัฒนา Backend (เพิ่มตาราง/API ใหม่)

สมมติว่าต้องการเพิ่มฟีเจอร์ **"Product"**

### Step 1: สร้าง Model (Database Table)
1.  เปิดไฟล์ [`backend/app/models.py`](backend/app/models.py)
2.  เพิ่ม Class ใหม่สำหรับตาราง `Product` โดยสืบทอดจาก `SQLModel`
    ```python
    class ProductBase(SQLModel):
        name: str = Field(index=True)
        price: float

    class Product(ProductBase, table=True):
        id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
        owner_id: uuid.UUID = Field(foreign_key="user.id", nullable=False)
        owner: User | None = Relationship(back_populates="products")

    class ProductCreate(ProductBase):
        pass

    class ProductPublic(ProductBase):
        id: uuid.UUID
        owner_id: uuid.UUID

    class ProductsPublic(SQLModel):
        data: list[ProductPublic]
        count: int
    ```
3.  อย่าลืมเพิ่มความสัมพันธ์ (Relationship) ในตาราง `User` หากจำเป็น

### Step 2: สร้าง Migration File
เมื่อแก้ไข Model เสร็จแล้ว ต้องสร้างไฟล์ Migration เพื่อบอกฐานข้อมูลให้สร้างตารางใหม่
1.  เปิด Terminal (ในโฟลเดอร์ `backend`)
2.  รันคำสั่ง:
    ```bash
    # Windows (PowerShell)
    python -m alembic revision --autogenerate -m "Add Product table"
    ```
3.  ตรวจสอบไฟล์ใหม่ใน [`backend/app/alembic/versions/`](backend/app/alembic/versions/) ว่าถูกต้องหรือไม่

### Step 3: อัปเดตฐานข้อมูล (Apply Migration)
1.  รันคำสั่งเพื่อสร้างตารางจริงในฐานข้อมูล:
    ```bash
    python -m alembic upgrade head
    ```

### Step 4: สร้าง API Endpoints
1.  สร้างไฟล์ใหม่ [`backend/app/api/routes/products.py`](backend/app/api/routes/)
2.  เขียน API Router (CRUD Operations):
    ```python
    from fastapi import APIRouter, Depends
    from app.deps import SessionDep, CurrentUser
    from app.models import Product, ProductCreate, ProductPublic, ProductsPublic

    router = APIRouter()

    @router.post("/", response_model=ProductPublic)
    def create_product(*, session: SessionDep, current_user: CurrentUser, product_in: ProductCreate):
        product = Product.model_validate(product_in, update={"owner_id": current_user.id})
        session.add(product)
        session.commit()
        session.refresh(product)
        return product

    @router.get("/", response_model=ProductsPublic)
    def read_products(session: SessionDep, skip: int = 0, limit: int = 100):
        # ... logic การดึงข้อมูล ...
        pass
    ```

### Step 5: ลงทะเบียน Router
1.  เปิดไฟล์ [`backend/app/api/main.py`](backend/app/api/main.py)
2.  เพิ่ม Router ที่สร้างใหม่เข้าไป:
    ```python
    from app.api.routes import products
    api_router.include_router(products.router, prefix="/products", tags=["products"])
    ```

---

## 3. การพัฒนา Frontend (เพิ่มหน้าเว็บใหม่)

### Step 1: อัปเดต API Client
เมื่อ Backend มี API ใหม่ Frontend ต้องรู้ด้วย
1.  ตรวจสอบว่า Backend รันอยู่ (http://localhost:8000)
2.  เปิด Terminal (ในโฟลเดอร์ `frontend`)
3.  รันคำสั่ง:
    ```bash
    npm run generate-client
    ```
    *ไฟล์ใน `frontend/src/client/` จะถูกอัปเดตอัตโนมัติ*

### Step 2: สร้าง Component
1.  สร้างโฟลเดอร์ [`frontend/src/components/Products/`](frontend/src/components/)
2.  สร้างไฟล์ Component เช่น `AddProduct.tsx`, `ProductList.tsx`
3.  เรียกใช้ API ผ่าน `ProductsService` (ที่ Gen มา) และ `useQuery/useMutation`

### Step 3: สร้าง Route (หน้าเว็บ)
1.  สร้างไฟล์ใน [`frontend/src/routes/_layout/products.tsx`](frontend/src/routes/_layout/)
2.  กำหนด Route และเชื่อมโยงกับ Component:
    ```tsx
    import { createFileRoute } from "@tanstack/react-router"
    import ProductList from "@/components/Products/ProductList"

    export const Route = createFileRoute("/_layout/products")({
      component: ProductList,
    })
    ```

### Step 4: เพิ่มเมนูใน Sidebar
1.  เปิดไฟล์ [`frontend/src/components/Sidebar/AppSidebar.tsx`](frontend/src/components/Sidebar/AppSidebar.tsx) (หรือไฟล์ที่จัดการเมนู)
2.  เพิ่ม Link ไปยัง `/products`

---

## 4. คำสั่งที่ใช้บ่อย (Common Commands)

### Backend
*   **รัน Server**: `fastapi dev app/main.py` (หรือ `uv run fastapi dev ...`)
*   **สร้าง Migration**: `python -m alembic revision --autogenerate -m "message"`
*   **อัปเดต DB**: `python -m alembic upgrade head`

### Frontend
*   **รัน Dev Server**: `npm run dev`
*   **อัปเดต Client**: `npm run generate-client`

---

**หมายเหตุ**: โครงสร้างไฟล์อาจมีการเปลี่ยนแปลงเล็กน้อยตามเวอร์ชันของ Template แต่หลักการทำงานจะเหมือนเดิมครับ

### การแยก User และ Admin ใน Frontend ของโปรเจกต์นี้

การแยก User และ Admin ใน Frontend ของโปรเจกต์นี้ มีการจัดการหลักๆ อยู่ 3 จุดครับ:

### 1. การแสดงผลเมนู (Sidebar)
ไฟล์: AppSidebar.tsx โค้ดส่วนนี้จะตรวจสอบว่า User ปัจจุบันเป็น Superuser (Admin) หรือไม่ ถ้าใช่จะเพิ่มเมนู "Admin" เข้าไป

```
const items = currentUser?.
is_superuser
  ? [...baseItems, { icon: Users, 
  title: "Admin", path: "/admin" }]
  : baseItems
```
### 2. การป้องกันการเข้าถึงหน้า (Route Guard)
ไฟล์: admin.tsx ในส่วน beforeLoad ของ Route /admin มีการตรวจสอบสิทธิ์ ถ้าไม่ใช่ Admin จะถูกดีดกลับไปหน้าแรกทันที (Redirect)

```
beforeLoad: async () => {
  const user = await UsersService.
  readUserMe()
  if (!user.is_superuser) { // 
  เช็คว่าเป็น Admin หรือไม่
    throw redirect({
      to: "/", // ถ้าไม่ใช่ 
      ให้กลับไปหน้า Home
    })
  }
},
```
### 3. ข้อมูล User (Auth Hook)
ไฟล์: useAuth.ts Hook นี้ทำหน้าที่ดึงข้อมูล User ปัจจุบันจาก Backend มาเก็บไว้ ซึ่งรวมถึงสถานะ is_superuser ที่เอาไปใช้ตรวจสอบในข้อ 1 และ 2 ครับ

สรุป:

- ถ้าอยาก ซ่อนเมนู : แก้ที่ AppSidebar.tsx
- ถ้าอยาก ห้ามเข้าหน้า : แก้ที่ beforeLoad ในไฟล์ Route นั้นๆ
- ตัวแปรสำคัญคือ user.is_superuser ครับ
