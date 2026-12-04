# Import python packages
import streamlit as st

from snowflake.snowpark.functions import col
import requests  


# Write directly to the app
st.title(":cup_with_straw: Customise Your Smoothie! :cup_with_straw:")
st.write("Choose the fruits you want in your custom Smoothie!")
# Get the current credentials
# session = get_active_session()
cnx = st.connection("snowflake")
session = cnx.session()
# Enter name
name_on_order = st.text_input("Name on Smoothie:")
st.write("The name on your Smoothie will be:", name_on_order)

# Get fruit options
my_dataframe = session.table("smoothies.public.fruit_options").select(col("FRUIT_NAME"), col('SEARCH_ON'))
#st.dataframe(data=my_dataframe, use_container_width=True)
#st.stop()
# convert the snowpark Dataframe to a Pandas Dataframe so we can use the LDC funciton
pd_df=my_dataframe.to_pandas()
#st.dataframe(pd_df)
#st.stop()

# Choose ingredients
ingredients_List = st.multiselect(
    "Choose up to 5 ingredients:",
    my_dataframe
    , max_selections=5
)
# Create ingredients string
if ingredients_list:
    ingredients_string = ''

    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + ' '

        search_on = pd_df.loc[
            pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'
        ].iloc[0]

        st.write('The search value for ', fruit_chosen, ' is ', search_on, '.')

        st.subheader(fruit_chosen + ' Nutrition Information')

        smoothiefroot_response = requests.get(
            f"https://my.smoothiefroot.com/api/fruit/{search_on}"
        )

        sf_df = st.dataframe(
            data=smoothiefroot_response.json(),
            use_container_width=True
        )


# Submit order button
time_to_insert = st.button("Submit Order")

if time_to_insert:

    if name_on_order and ingredients_List:

        my_insert_stmt = """
        INSERT INTO smoothies.public.orders (ingredients, name_on_order)
        VALUES (?, ?)
        """
        session.sql(
            my_insert_stmt,
            params=[ingredients_string.strip(), name_on_order]
        ).collect()

        st.success("Your Smoothie is ordered!", icon="✅")

    else:
        st.warning("Please enter your name and choose ingredients.")






