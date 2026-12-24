import streamlit as st
import pandas as pd
from datetime import datetime
from database.db import create_tables, SessionLocal
from database import models

create_tables()
st.set_page_config(
    page_title="Dairy Smart AI",
    page_icon="🥛",
    layout="wide"
)

st.title("🥛 Dairy Smart AI")
st.subheader("سیستم هوشمند مدیریت و تحلیل کسب‌وکار لبنیاتی")

st.sidebar.title("منوی مدیریت")

menu = st.sidebar.radio(
    "انتخاب بخش",
    [
        "داشبورد",
        "مدیریت محصولات",
        "ثبت فروش",
        "مدیریت موجودی",
        "گزارش‌ها"
    ]
)

if menu == "داشبورد":
    st.header("داشبورد مدیریتی")
    col1, col2, col3 = st.columns(3)

    col1.metric("تعداد محصولات", "0")
    col2.metric("موجودی کل", "0")
    col3.metric("فروش امروز", "0")

    st.info("به داشبورد Dairy Smart AI خوش آمدید.")

elif menu == "مدیریت محصولات":
    st.header("ثبت محصولات لبنی")

    name = st.text_input("نام محصول")
    unit = st.selectbox("واحد محصول", ["عدد", "کیلوگرم", "لیتر", "بسته"])
    buy_price = st.number_input("قیمت خرید", min_value=0)
    sell_price = st.number_input("قیمت فروش", min_value=0)
    quantity = st.number_input("موجودی اولیه", min_value=0)

    if st.button("ثبت محصول"):
        if name:
            db = SessionLocal()
            try:
                new_product = models.Product(
                    name=name,
                    unit=unit,
                    buy_price=buy_price,
                    sell_price=sell_price,
                    quantity=quantity
                )

                db.add(new_product)
                db.commit()

                st.success(f"محصول {name} با موفقیت ذخیره شد.")

            except Exception as e:
                db.rollback()
                st.error(f"خطا در ذخیره محصول: {e}")

            finally:
                db.close()

        else:
            st.warning("لطفاً نام محصول را وارد کنید.")
            st.subheader("فهرست محصولات ثبت‌شده")

    db = SessionLocal()
    try:
        products = db.query(models.Product).all()

        if products:
            product_data = []

            for product in products:
                product_data.append({
                    "نام محصول": product.name,
                    "واحد": product.unit,
                    "قیمت خرید": product.buy_price,
                    "قیمت فروش": product.sell_price,
                    "موجودی": product.quantity
                })

            st.dataframe(product_data, use_container_width=True)
            st.subheader("ویرایش محصول")

            product_options = {
                f"{p.id} - {p.name}": p.id
                for p in products
            }

            selected_product = st.selectbox(
                "انتخاب محصول برای ویرایش",
                list(product_options.keys())
            )
            selected_id = product_options[selected_product]

            selected_product_data = db.query(models.Product).filter(
                models.Product.id == selected_id
            ).first()

            edit_name = st.text_input(
                "نام محصول",
                value=selected_product_data.name,
                key="edit_name"
            )

            edit_buy_price = st.number_input(
                "قیمت خرید جدید",
                min_value=0.0,
                value=float(selected_product_data.buy_price),
                key="edit_buy"
            )

            edit_sell_price = st.number_input(
                "قیمت فروش جدید",
                min_value=0.0,
                value=float(selected_product_data.sell_price),
                key="edit_sell"
            )

            edit_quantity = st.number_input(
                "موجودی جدید",
                min_value=0.0,
                value=float(selected_product_data.quantity),
                key="edit_quantity"
            )
            if st.button("ذخیره تغییرات"):
                selected_product_data.name = edit_name
                selected_product_data.buy_price = edit_buy_price
                selected_product_data.sell_price = edit_sell_price
                selected_product_data.quantity = edit_quantity

                try:
                    db.commit()
                    st.success("اطلاعات محصول با موفقیت ویرایش شد.")
                    st.rerun()

                except Exception as e:
                    db.rollback()
                    st.error(f"خطا در ویرایش محصول: {e}")

        else:
            st.info("هنوز محصولی ثبت نشده است.")

    finally:
        db.close()