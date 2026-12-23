# Mermaid syntax notes

Basic syntax, checked against the official Mermaid documentation (<https://mermaid.js.org>) in December 2026. For anything not listed here, look it up there.

## Checklist for a check by hand

1. The first line is the diagram type, spelled exactly: `flowchart LR`, `sequenceDiagram`, `stateDiagram-v2`, `erDiagram`, `classDiagram`, `gantt`.
2. Every `subgraph`, `alt`, `opt`, `loop`, `par` and braced block is closed (`end` or `}`).
3. Every flowchart label with anything other than letters, digits and spaces is in double quotes.
4. No label or identifier is the bare lower-case word `end`.
5. Every identifier is spelled the same everywhere. A typo silently creates a new node.
6. No double quote inside a quoted label. Use `#quot;`.
7. Comments start with `%%` on their own line and contain no braces.

## Flowchart

```mermaid
flowchart LR
    user["User"] -->|"HTTPS"| gw["API gateway"]
    gw --> check{"Token valid?"}
    check -->|"yes"| svc["Order service"]
    check -->|"no"| deny["401 response"]
    subgraph data["Data zone"]
        db[("Orders DB")]
    end
    svc -.->|"async"| db
```

- Directions: `TB` (or `TD`), `BT`, `LR`, `RL`.
- Links: `-->` arrow, `---` line, `-.->` dotted, `==>` thick.
- Shapes: `[ ]` rectangle, `( )` rounded, `{ }` decision, `[( )]` database, `(( ))` circle.
- Lower-case `end` as node text breaks the flowchart. Write `End`.
- After `---`, a node that starts with `o` or `x` turns into a circle or cross edge: `A---oB`. Put a space before it or use a capital letter.
- A `direction` inside a subgraph is ignored when a node inside it is linked to something outside. Link to the subgraph itself to keep it.
- Special characters can be written as entity codes, for example `#quot;` or `#35;` for `#`.

## Sequence diagram

```mermaid
sequenceDiagram
    autonumber
    participant C as Client
    participant S as Server
    C->>S: Request
    alt accepted
        S-->>C: 200 OK
    else rejected
        S-->>C: 403 Forbidden
    end
    Note over C,S: Connection stays open
```

- `->>` solid with arrowhead (call), `-->>` dotted with arrowhead (reply), `-x` solid with a cross (lost), `-)` open arrow (asynchronous).
- Blocks: `alt`/`else`, `opt`, `loop`, `par`/`and`. Each one closes with `end`.
- Activation: `activate S` and `deactivate S`, or `+` and `-` after the arrow (`C->>+S`, `S-->>-C`). They must balance.
- The word `end` in a message can break the diagram. Reword it or put it in quotes or brackets.
- A semicolon can end a statement. In message text write `#59;`.

## State diagram

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Connecting: start
    Connecting --> Up: handshake done
    Connecting --> Idle: timeout
    Up --> [*]
    state "Waiting for retry" as Retry
    Up --> Retry: link lost
    Retry --> Connecting: timer expired
```

- `[*]` is the start or the end, depending on the arrow direction.
- An identifier has no spaces. Use `state "Long text" as Id`.
- Text after the colon is the event that causes the change.

## Entity relationship diagram

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_LINE : contains
    ORDER {
        int id PK
        int customer_id FK
        string status
    }
```

| Left | Right | Meaning |
|---|---|---|
| `\|o` | `o\|` | Zero or one |
| `\|\|` | `\|\|` | Exactly one |
| `}o` | `o{` | Zero or more |
| `}\|` | `\|{` | One or more |

- `--` is an identifying relationship, `..` a non-identifying one.
- An attribute is written type first, then name, then optional keys (`PK`, `FK`, `UK`) and a quoted comment.
- Add a label after the colon. Quote it if it has more than one word.

## Class diagram

```mermaid
classDiagram
    class Store {
        +String name
        +save(item) bool
    }
    Store <|-- FileStore
    Service --> Store : uses
```

- `<|--` inheritance, `<|..` implementation, `*--` composition, `o--` aggregation, `-->` association, `..>` dependency.
- Visibility: `+` public, `-` private, `#` protected, `~` package.

## Gantt

```mermaid
gantt
    title Migration
    dateFormat YYYY-MM-DD
    section Prepare
        Inventory       :done, inv, 2026-01-05, 5d
        Pilot           :pilot, after inv, 10d
    section Roll out
        Wave 1          :crit, w1, after pilot, 5d
        Sign-off        :milestone, after w1, 0d
```

- The colon separates the task name from its data, so do not use a colon in the name.
- Order of the data: tags (`done`, `active`, `crit`, `milestone`), identifier, start, then end or duration.
