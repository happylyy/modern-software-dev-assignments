# Week2 请求时序图

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant B as Browser (index.html)
    participant A as FastAPI App (main.py)
    participant R as Router (action_items.py / notes.py)
    participant S as Service (extract.py)
    participant D as DB Layer (db.py)
    participant DB as SQLite

    U->>B: 输入笔记并点击 Extract
    B->>A: POST /action-items/extract
    A->>R: 分发到 action_items.extract()
    R->>R: 校验 payload.text
    alt save_note = true
        R->>D: insert_note(text)
        D->>DB: INSERT INTO notes
        DB-->>D: note_id
        D-->>R: note_id
    end
    R->>S: extract_action_items(text)
    S-->>R: items[]
    R->>D: insert_action_items(items, note_id)
    D->>DB: INSERT INTO action_items ...
    DB-->>D: item_ids[]
    D-->>R: item_ids[]
    R-->>A: JSON {note_id, items}
    A-->>B: 200 OK + JSON
    B-->>U: 渲染任务列表

    U->>B: 勾选完成某项
    B->>A: POST /action-items/{id}/done
    A->>R: mark_done()
    R->>D: mark_action_item_done(id, done)
    D->>DB: UPDATE action_items SET done=?
    DB-->>D: success
    D-->>R: success
    R-->>A: {id, done}
    A-->>B: 200 OK
```