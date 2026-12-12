import psycopg2
import pandas as pd

try:
    # Устанавливаем соединение
    connection = psycopg2.connect(
       host="localhost",          # База в контейнере, но доступна через localhost
       port="5435",               # Порт из секции ports
        user="postgres",           # POSTGRES_USER
        password="student",        # POSTGRES_PASSWORD
        database="student_task"          # POSTGRES_DB
    )
    print("✓ Подключение установлено")

    query = """ SELECT pr.name, pr.category, ps.price FROM products pr left JOIN prices ps ON pr.id = ps.product_id """
    #   df = pd.read_sql(query, "postgresql://postgres:student@localhost:5435/student_task")
    df = pd.read_sql(query, connection)
    #df = pd.read_sql(query, "postgresql://postgres:student@localhost:5435/student_task")
    #print(df)
    #print(df.info())
    #print(f"\nВсего записей: {len(df)}")
   # print(df)
    print(f"\nВсего записей: {len(df)}")

    metrics = {
        'Среднее (mean)': df['price'].mean(),
        'Медиана (median)': df['price'].median(),
        'Ст. отклонение (std)': df['price'].std(),
        'Минимум (min)': df['price'].min(),
        'Максимум (max)': df['price'].max(),
    }
    for name, val in metrics.items():
        print(f"  {name:30s}: {val:.2f} руб")

    q1 = df['price'].quantile(0.25)
    q2 = df['price'].quantile(0.50)
    q3 = df['price'].quantile(0.75)
    iqr = q3 - q1
    print(f"Q1 = {q1:.2f}, Q2 = {q2:.2f}, Q3 = {q3:.2f}, IQR = {iqr:.2f}")
    # 2. Товары с ценой выше Q3
    above_q3 = df.loc[df["price"] > q3, ["name", "category"]]
    print(above_q3)

    result = (
        df.groupby("category")["price"]
        .agg(
            count="count",
            mean="mean",
            median="median",
            std="std",
        )
        .sort_values("mean", ascending=False)
    )

    print(result)

    spread = (
        df.groupby("name")
        .agg(min_price=("price", "min"),
             max_price=("price", "max"))
    )
    spread["diff"] = spread["max_price"] - spread["min_price"]

    top5 = spread.nlargest(5, "diff")
    print(top5)

    connection.close()


except Exception as error:
    print(f"Ошибка при подключении: {error}")
    connection.close()