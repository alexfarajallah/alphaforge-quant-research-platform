"""SQLAlchemy-backed market-data repository."""

from datetime import date

import pandas as pd
from sqlalchemy import Engine, delete, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from alphaforge.data.cleaning import clean_market_data
from alphaforge.db.database import create_db_engine, create_session_factory, init_db
from alphaforge.db.models import MarketPrice


class MarketDataRepository:
    """Persist and load cleaned market data."""

    def __init__(self, engine: Engine | None = None) -> None:
        self.engine = engine or create_db_engine()
        init_db(self.engine)
        self.session_factory = create_session_factory(self.engine)

    def save_prices(self, frame: pd.DataFrame, replace: bool = True) -> int:
        """Save cleaned market data using dialect-native upsert where possible."""

        cleaned = clean_market_data(frame)
        rows = [
            {
                "date": row.date.date() if hasattr(row.date, "date") else row.date,
                "symbol": row.symbol,
                "open": float(row.open),
                "high": float(row.high),
                "low": float(row.low),
                "close": float(row.close),
                "adjusted_close": float(row.adjusted_close),
                "volume": int(row.volume),
            }
            for row in cleaned.itertuples(index=False)
        ]
        if not rows:
            return 0

        with self.session_factory() as session:
            if replace:
                self._delete_existing(session, cleaned)
            self._insert_rows(session, rows)
            session.commit()
        return len(rows)

    def load_prices(
        self,
        symbols: list[str] | None = None,
        start_date: str | date | None = None,
        end_date: str | date | None = None,
    ) -> pd.DataFrame:
        """Load cleaned market data from the database."""

        statement = select(MarketPrice)
        if symbols:
            statement = statement.where(
                MarketPrice.symbol.in_([symbol.upper() for symbol in symbols])
            )
        if start_date:
            statement = statement.where(MarketPrice.date >= pd.Timestamp(start_date).date())
        if end_date:
            statement = statement.where(MarketPrice.date <= pd.Timestamp(end_date).date())
        statement = statement.order_by(MarketPrice.symbol, MarketPrice.date)

        with self.session_factory() as session:
            rows = session.execute(statement).scalars().all()
        frame = pd.DataFrame(
            [
                {
                    "date": row.date,
                    "symbol": row.symbol,
                    "open": row.open,
                    "high": row.high,
                    "low": row.low,
                    "close": row.close,
                    "adjusted_close": row.adjusted_close,
                    "volume": row.volume,
                }
                for row in rows
            ]
        )
        if frame.empty:
            return frame
        return clean_market_data(frame)

    def _delete_existing(self, session: Session, frame: pd.DataFrame) -> None:
        symbols = sorted(frame["symbol"].unique().tolist())
        start = pd.Timestamp(frame["date"].min()).date()
        end = pd.Timestamp(frame["date"].max()).date()
        session.execute(
            delete(MarketPrice).where(
                MarketPrice.symbol.in_(symbols),
                MarketPrice.date >= start,
                MarketPrice.date <= end,
            )
        )

    def _insert_rows(self, session: Session, rows: list[dict[str, object]]) -> None:
        dialect = self.engine.dialect.name
        if dialect == "postgresql":
            for chunk in _chunks(rows, size=1_000):
                pg_statement = pg_insert(MarketPrice).values(chunk)
                update_columns = {
                    column.name: getattr(pg_statement.excluded, column.name)
                    for column in MarketPrice.__table__.columns
                    if column.name not in {"id", "symbol", "date"}
                }
                session.execute(
                    pg_statement.on_conflict_do_update(
                        index_elements=["symbol", "date"],
                        set_=update_columns,
                    )
                )
            return
        if dialect == "sqlite":
            # SQLite commonly caps bound variables at 999. With eight columns,
            # modest chunks keep local offline demos reliable.
            for chunk in _chunks(rows, size=100):
                sqlite_statement = sqlite_insert(MarketPrice).values(chunk)
                update_columns = {
                    column.name: getattr(sqlite_statement.excluded, column.name)
                    for column in MarketPrice.__table__.columns
                    if column.name not in {"id", "symbol", "date"}
                }
                session.execute(
                    sqlite_statement.on_conflict_do_update(
                        index_elements=["symbol", "date"],
                        set_=update_columns,
                    )
                )
            return
        session.add_all(MarketPrice(**row) for row in rows)


def _chunks(rows: list[dict[str, object]], size: int) -> list[list[dict[str, object]]]:
    return [rows[index : index + size] for index in range(0, len(rows), size)]
