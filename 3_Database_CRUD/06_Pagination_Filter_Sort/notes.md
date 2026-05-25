# Pagination, Filtering & Sorting

Real APIs don't dump all records at once. I need to paginate (limit results), filter (narrow down), and sort (order results).

## Pagination — offset/limit Pattern

```python
@app.get("/items")
def list_items(skip: int = 0, limit: int = 20, session: Session = Depends(get_session)):
    items = session.exec(select(Item).offset(skip).limit(limit)).all()
    return items
```

- `skip=0&limit=20` → first 20 items (page 1)
- `skip=20&limit=20` → next 20 items (page 2)
- `skip=40&limit=20` → page 3

## Page-Based Pagination (friendlier)

```python
@app.get("/items")
def list_items(page: int = 1, size: int = 20, session: Session = Depends(get_session)):
    skip = (page - 1) * size
    items = session.exec(select(Item).offset(skip).limit(size)).all()
    return items
```

## Pagination Response with Metadata

```python
class PaginatedResponse(SQLModel):
    items: list[ItemResponse]
    total: int
    page: int
    size: int
    pages: int

@app.get("/items", response_model=PaginatedResponse)
def list_items(page: int = 1, size: int = 20, session: Session = Depends(get_session)):
    total = session.exec(select(func.count(Item.id))).one()
    items = session.exec(select(Item).offset((page-1)*size).limit(size)).all()
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size,
    )
```

## Filtering — Query Parameters

```python
@app.get("/tasks")
def list_tasks(
    status: str | None = None,
    priority: str | None = None,
    owner_id: int | None = None,
    session: Session = Depends(get_session),
):
    query = select(Task)

    if status:
        query = query.where(Task.status == status)
    if priority:
        query = query.where(Task.priority == priority)
    if owner_id:
        query = query.where(Task.owner_id == owner_id)

    return session.exec(query).all()
```

## Search (partial match)

```python
@app.get("/tasks/search")
def search_tasks(q: str, session: Session = Depends(get_session)):
    query = select(Task).where(Task.title.contains(q))
    return session.exec(query).all()
```

## Sorting

```python
from sqlmodel import select, col

@app.get("/tasks")
def list_tasks(
    sort_by: str = "created_at",
    order: str = "desc",
    session: Session = Depends(get_session),
):
    query = select(Task)

    # Map string to column
    sort_column = getattr(Task, sort_by, Task.created_at)

    if order == "desc":
        query = query.order_by(col(sort_column).desc())
    else:
        query = query.order_by(col(sort_column).asc())

    return session.exec(query).all()
```

## Combining Everything

```
GET /tasks?status=todo&priority=high&sort_by=created_at&order=desc&page=1&size=10
```

This gives: high-priority todo tasks, newest first, first page of 10.

## Reusable Pagination Dependency

```python
class PaginationParams:
    def __init__(self, page: int = 1, size: int = 20):
        self.page = max(1, page)
        self.size = min(100, max(1, size))  # cap at 100
        self.skip = (self.page - 1) * self.size

@app.get("/tasks")
def list_tasks(pagination: PaginationParams = Depends(), session: Session = Depends(get_session)):
    tasks = session.exec(select(Task).offset(pagination.skip).limit(pagination.size)).all()
    return tasks
```

## Key Takeaways

- `offset(skip).limit(size)` for pagination
- Chain `.where()` for filters — each condition narrows results
- `.order_by(col(field).desc())` for sorting
- `.contains(q)` for simple text search
- Always cap `size` to prevent requesting 1M rows
- Combine all three: filter → sort → paginate
- Use a Depends class to reuse pagination logic across endpoints
