erDiagram

    CUSTOMER ||--o| CUSTOMER_PROFILE : has
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--o{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : included_in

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
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    ORDER {
        bigint id PK
        bigint customer_id FK
        varchar order_number UK
        decimal amount
        varchar status
        datetime created_at
        datetime updated_at
    }

    ORDER_ITEM {
        bigint id PK
        bigint order_id FK
        bigint product_id FK
        integer quantity
        decimal unit_price
    }