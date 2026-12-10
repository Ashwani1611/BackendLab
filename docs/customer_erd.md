
# BackendLab - Customer Management ER Diagram

```mermaid
erDiagram

    CUSTOMER ||--o{ ORDER : places
    CUSTOMER ||--o| CUSTOMER_PROFILE : has
    CUSTOMER }o--o{ PRODUCT : purchases

    CUSTOMER {
        bigint id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar phone
        varchar company
        date date_of_birth
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    ORDER {
        bigint id PK
        bigint customer_id FK
        varchar order_number UK
        decimal amount
        datetime created_at
    }

    CUSTOMER_PROFILE {
        bigint id PK
        bigint customer_id FK,UK
        text address
        text bio
        varchar website
    }

    PRODUCT {
        bigint id PK
        varchar name
        decimal price
    }
```
