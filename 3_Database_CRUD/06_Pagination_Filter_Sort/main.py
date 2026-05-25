"""
Pagination, Filtering & Sorting Demo
=======================================
Run: uvicorn main:app --reload
Seeds 50 products on startup for testing.
"""

import random
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, Query
from sqlmodel import SQLModel, Session, Field, create_engine, select, col, func

# ============ MODELS ============

class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, index=True)
    category: str = Field(max_length=50, index=True)
    price: float = Field(gt=0)
    in_stock: bool = Field(default=True)
    rating: float = Field(default=0, ge=0, le=5)
    created_at: datetime = Field(default_factory=datetime.now)


class ProductResponse(SQLModel):
    id: int
    name: str
    category: str
    price: float
    in_stock: bool
    rating: float
    created_at: datetime


class PaginatedProducts(SQLModel):
    items: list[ProductResponse]
    total: int
    page: int
    size: int
    pages: int


# ============ DATABASE ============

engine = create_engine("sqlite:///./pagination_demo.db", connect_args={"check_same_thread": False})


def get_session():
    with Session(engine) as session:
        yield session


# ============ PAGINATION DEPENDENCY ============

class PaginationParams:
    """Reusable pagination — page & size with limits."""

    def __init__(self, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
        self.page = page
        self.size = size
        self.skip = (page - 1) * size


# ============ APP ============

app = FastAPI(title="Pagination, Filter & Sort Demo")


@app.on_event("startup")
def startup():
    SQLModel.metadata.create_all(engine)
    _seed_data()


def _seed_data():
    """Seed 50 products for demo."""
    with Session(engine) as session:
        if session.exec(select(Product)).first():
            return  # already seeded

        categories = ["electronics", "clothing", "books", "food", "sports"]
        products = []
        for i in range(50):
            products.append(Product(
                name=f"Product {i+1}",
                category=random.choice(categories),
                price=round(random.uniform(100, 50000), 2),
                in_stock=random.choice([True, True, True, False]),
                rating=round(random.uniform(1, 5), 1),
                created_at=datetime.now() - timedelta(days=random.randint(0, 90)),
            ))
        session.add_all(products)
        session.commit()


@app.get("/")
def root():
    return {"message": "Pagination Demo — 50 products seeded", "docs": "/docs"}


# ============ BASIC PAGINATION ============

@app.get("/products/basic", response_model=list[ProductResponse])
def list_products_basic(skip: int = 0, limit: int = 10, session: Session = Depends(get_session)):
    """
    Basic offset/limit pagination.
    - skip=0, limit=10 → first 10
    - skip=10, limit=10 → next 10
    """
    products = session.exec(select(Product).offset(skip).limit(limit)).all()
    return products


# ============ PAGINATED WITH METADATA ============

@app.get("/products", response_model=PaginatedProducts)
def list_products(
    pagination: PaginationParams = Depends(),
    session: Session = Depends(get_session),
):
    """
    Page-based pagination with total count.
    Try: /products?page=2&size=5
    """
    total = session.exec(select(func.count(Product.id))).one()
    items = session.exec(
        select(Product).offset(pagination.skip).limit(pagination.size)
    ).all()

    return PaginatedProducts(
        items=items,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )


# ============ FILTERING ============

@app.get("/products/filter", response_model=list[ProductResponse])
def filter_products(
    category: str | None = None,
    in_stock: bool | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    min_rating: float | None = None,
    session: Session = Depends(get_session),
):
    """
    Filter by category, stock, price range, rating.
    Try: /products/filter?category=electronics&min_price=1000&in_stock=true
    """
    query = select(Product)

    if category:
        query = query.where(Product.category == category)
    if in_stock is not None:
        query = query.where(Product.in_stock == in_stock)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    if min_rating is not None:
        query = query.where(Product.rating >= min_rating)

    return session.exec(query).all()


# ============ SEARCH ============

@app.get("/products/search", response_model=list[ProductResponse])
def search_products(q: str = Query(min_length=1), session: Session = Depends(get_session)):
    """
    Text search on product name.
    Try: /products/search?q=Product 1
    """
    query = select(Product).where(Product.name.contains(q))
    return session.exec(query).all()


# ============ SORTING ============

ALLOWED_SORT_FIELDS = {"name", "price", "rating", "created_at", "category"}

@app.get("/products/sorted", response_model=list[ProductResponse])
def sorted_products(
    sort_by: str = Query("created_at", description="Field to sort by"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    limit: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session),
):
    """
    Sort products by any field.
    Try: /products/sorted?sort_by=price&order=asc&limit=5
    """
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = "created_at"

    sort_column = getattr(Product, sort_by)

    if order == "desc":
        query = select(Product).order_by(col(sort_column).desc())
    else:
        query = select(Product).order_by(col(sort_column).asc())

    return session.exec(query.limit(limit)).all()


# ============ COMBINED: FILTER + SORT + PAGINATE ============

@app.get("/products/advanced", response_model=PaginatedProducts)
def advanced_query(
    # Filters
    category: str | None = None,
    in_stock: bool | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    # Sort
    sort_by: str = Query("created_at"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    # Pagination
    pagination: PaginationParams = Depends(),
    session: Session = Depends(get_session),
):
    """
    The full combo: filter → sort → paginate.
    Try: /products/advanced?category=electronics&sort_by=price&order=asc&page=1&size=5
    """
    query = select(Product)

    # Apply filters
    if category:
        query = query.where(Product.category == category)
    if in_stock is not None:
        query = query.where(Product.in_stock == in_stock)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)

    # Count total (before pagination)
    count_query = select(func.count()).select_from(query.subquery())
    total = session.exec(count_query).one()

    # Apply sort
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = "created_at"
    sort_column = getattr(Product, sort_by)
    if order == "desc":
        query = query.order_by(col(sort_column).desc())
    else:
        query = query.order_by(col(sort_column).asc())

    # Apply pagination
    items = session.exec(query.offset(pagination.skip).limit(pagination.size)).all()

    return PaginatedProducts(
        items=items,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size,
    )
