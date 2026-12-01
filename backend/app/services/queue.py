from datetime import date


def get_or_create_queue(cursor, department_id: int, day: date):
    cursor.execute(
        "INSERT IGNORE INTO queues (department_id, queue_date) VALUES (%s, %s)",
        (department_id, day),
    )

    cursor.execute(
        "SELECT queue_id, status, last_token_number FROM queues "
        "WHERE department_id = %s AND queue_date = %s FOR UPDATE",
        (department_id, day),
    )
    return cursor.fetchone()


def next_token_number(cursor, queue_id: int) -> int:
    cursor.execute(
        "UPDATE queues SET last_token_number = last_token_number + 1 "
        "WHERE queue_id = %s",
        (queue_id,),
    )

    cursor.execute(
        "SELECT last_token_number FROM queues WHERE queue_id = %s",
        (queue_id,),
    )
    row = cursor.fetchone()
    return row["last_token_number"]


def log_token_event(
    cursor, token_id: int, actor_user_id: int, from_status, to_status: str, note=None
):
    cursor.execute(
        "INSERT INTO token_events (token_id, actor_user_id, from_status, to_status, note) "
        "VALUES (%s, %s, %s, %s, %s)",
        (token_id, actor_user_id, from_status, to_status, note),
    )


def get_doctor_by_user(cursor, user_id: int):
    cursor.execute(
        "SELECT doctor_id, department_id FROM doctors "
        "WHERE user_id = %s AND is_active = TRUE",
        (user_id,),
    )
    return cursor.fetchone()


def doctor_is_busy(cursor, doctor_id: int) -> bool:
    cursor.execute(
        "SELECT t.token_id FROM tokens t "
        "JOIN queues q ON q.queue_id = t.queue_id "
        "WHERE t.doctor_id = %s AND t.status IN ('Called', 'Serving') "
        "AND q.queue_date = CURDATE() "
        "LIMIT 1 FOR UPDATE OF t",
        (doctor_id,),
    )
    return cursor.fetchone() is not None


def find_next_waiting_token(cursor, queue_id: int, doctor_id: int):
    cursor.execute(
        "SELECT t.token_id, t.token_number FROM tokens t "
        "LEFT JOIN appointments a ON a.appointment_id = t.appointment_id "
        "WHERE t.queue_id = %s AND t.status = 'Waiting' "
        "AND (t.appointment_id IS NULL OR a.doctor_id = %s) "
        "ORDER BY t.priority DESC, t.token_number ASC "
        "LIMIT 1 FOR UPDATE OF t",
        (queue_id, doctor_id),
    )
    return cursor.fetchone()


PRIORITY_RANK = {"Normal": 1, "Senior": 2, "Emergency": 3}


def count_ahead(cursor, queue_id: int, priority: str, token_number: int) -> int:
    rank = PRIORITY_RANK[priority]
    cursor.execute(
        "SELECT COUNT(*) AS ahead FROM tokens "
        "WHERE queue_id = %s AND status = 'Waiting' "
        "AND (priority + 0 > %s OR (priority + 0 = %s AND token_number < %s))",
        (queue_id, rank, rank, token_number),
    )
    return cursor.fetchone()["ahead"]