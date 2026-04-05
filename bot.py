
import logging
import os
import json
import openai
import requests

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Configuration
TELEGRAM_BOT_TOKEN = "8761901786:AAHr2GBgaj7n6SMXuqyxq68HvEHAFJOPShY"
OPENAI_API_KEY = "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"
PRINTIFY_API_KEY = "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJhdWQiOiIzN2Q0YmQzMDM1ZmUxMWU5YTgwM2FiN2VlYjNjY2M5NyIsImp0aSI6ImQ5ZWU5NGRjN2I2MDVhZGY4YWVlZDU4MDA5MWQ2M2I0YTM5Mjg5MmU3MWYwYjBlYWI2MDY1ODZiNzNhOWQ1MWQyMDEwOGRmOWU3MWJkYzk2IiwiaWF0IjoxNzc1MTkxNDA1LjczODkxMywibmJmIjoxNzc1MTkxNDA1LjczODkxNSwiZXhwIjoxODA2NzI3NDA1LjczMzA1Miwic3ViIjoiMjY4NDIyMzkiLCJzY29wZXMiOlsic2hvcHMubWFuYWdlIiwic2hvcHMucmVhZCIsImNhdGFsb2cucmVhZCIsIm9yZGVycy5yZWFkIiwib3JkZXJzLndyaXRlIiwicHJvZHVjdHMucmVhZCIsInByb2R1Y3RzLndyaXRlIiwid2ViaG9va3MucmVhZCIsIndlYmhvb2tzLndyaXRlIiwidXBsb2Fkcy5yZWFkIiwidXBsb2Fkcy53cml0ZSIsInByaW50X3Byb3ZpZGVycy5yZWFkIiwidXNlci5pbmZvIl19.n49pScgJbzooglcoOy68v4IzY2iE_zKxgzalmMl1SiAiEz6YMYD5GaIn_QbVSTczDoXYdB_V8Y_EzBg80B-a4rRxjgpIUntJaNDzVHye1cG9FJznlVx14IdlluUHj5a5QHKATbrKujfNHp9_tW6t2myXHoweMj5XlNGGCAiGrNiIG7Jeh6Zr-RhRN734mXg4L6VYJBsUUIbjRGLSPAwp5xsXtWI6tpujsMYFANMvjoGlk4GKWIwmaYFfelFQGCqxCLlyv2NIiCtGc7Gfu5YkCFJOuauXchp50Q4HSdS0EP-BrWDGTwAUhejL8oNmRZGrvuZIn6mG3be32eOEvWiBzm4PHIW-6Y_TKA8BdEpYrkrfEeXmmSvsN58XYP0XAgtVN7hXJQBX2FK-V5waMzOfO3hVjJVAQNYUPLWgIorcMTpT_KNbqCBrlY4kK7fhIUK2HP7f3hBeEotLhmITlx_vU323-l6ZwAtlJCY4vig3qSDxatutgnjZZyIFOZeoB1gnrfs34kBit39dJjMIYDJwgiLT6mOQ5BSVGvwhgVTZKGsjiZ3NM96-hirx8Ssl1MYQ06C4h3efDlP_HHXzMGqvO7fDfLcQ7g-uGtzW7fHQr1YeqB-JrLmxs13dqNlC3oTs0WHF83k5HvKXhb7PbLvH7uNA4MbtQr23NALoiWkQw"
PRINTIFY_SHOP_ID = "27029298" # Obtained from previous step

# Set up OpenAI API key
openai.api_key = OPENAI_API_KEY

# Set up logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Bot Commands ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    user = update.effective_user
    await update.message.reply_html(
        f"Hi {user.mention_html()}! Welcome to Durfal Coffee Shop Assistant. "
        "I can help you manage your Printify store, answer customer questions, and more. "
        "Type /help to see all available commands."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /help is issued."""
    help_text = (
        "*Durfal Coffee Shop Bot Commands:*

"
        "/start - Welcome message and menu\n"
        "/help - List all commands\n"
        "/priority - Mark a message as important (reply to a message with this command)\n"
        "/summarize - Summarize a long message (reply to a message with this command)\n"
        "/products - List all Printify products\n"
        "/orders - Show recent Printify orders\n"
        "/createproduct [name] - Create a new product (basic)\n"
        "/shopinfo - Show store information\n"
        "/caption [product name] - Generate a social media caption for a product\n"
        "/hashtags [niche] - Generate relevant hashtags\n"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

# --- Printify API Functions ---

def get_printify_headers():
    return {
        "Authorization": f"Bearer {PRINTIFY_API_KEY}",
        "Content-Type": "application/json"
    }

async def shop_info(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Get Printify shop information."""
    url = f"https://api.printify.com/v1/shops/{PRINTIFY_SHOP_ID}.json"
    response = requests.get(url, headers=get_printify_headers())
    if response.status_code == 200:
        shop_data = response.json()
        message = (
            f"*Shop Name:* {shop_data.get('title', 'N/A')}\n"
            f"*Sales Channel:* {shop_data.get('sales_channel', 'N/A')}\n"
            f"*Connected:* {shop_data.get('connected', 'N/A')}"
        )
    else:
        message = f"Error fetching shop info: {response.status_code} - {response.text}"
    await update.message.reply_text(message, parse_mode="Markdown")

async def products(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """List all Printify products."""
    url = f"https://api.printify.com/v1/shops/{PRINTIFY_SHOP_ID}/products.json"
    response = requests.get(url, headers=get_printify_headers())
    if response.status_code == 200:
        products_data = response.json()
        if products_data['data']:
            message = "*Your Printify Products:*\n"
            for product in products_data['data']:
                message += f"- {product.get('title', 'N/A')} (ID: {product.get('id', 'N/A')})\n"
        else:
            message = "No products found in your Printify store."
    else:
        message = f"Error fetching products: {response.status_code} - {response.text}"
    await update.message.reply_text(message, parse_mode="Markdown")

async def orders(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show recent Printify orders."""
    url = f"https://api.printify.com/v1/shops/{PRINTIFY_SHOP_ID}/orders.json"
    response = requests.get(url, headers=get_printify_headers())
    if response.status_code == 200:
        orders_data = response.json()
        if orders_data['data']:
            message = "*Your Recent Printify Orders:*\n"
            for order in orders_data['data']:
                message += (
                    f"- Order ID: {order.get('id', 'N/A')}\n"
                    f"  Status: {order.get('status', 'N/A')}\n"
                    f"  Total: {order.get('total_price', 'N/A')} {order.get('currency', 'N/A')}\n"
                )
        else:
            message = "No recent orders found."
    else:
        message = f"Error fetching orders: {response.status_code} - {response.text}"
    await update.message.reply_text(message, parse_mode="Markdown")

async def create_product(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Create a new basic Printify product."""
    if not context.args:
        await update.message.reply_text("Usage: /createproduct [product name]")
        return

    product_name = " ".join(context.args)
    # This is a very basic product creation. In a real scenario, you'd need more details.
    # For simplicity, we'll create a placeholder product.
    payload = {
        "title": product_name,
        "description": f"A custom product for {product_name}",
        "blueprint_id": 6,
        "print_provider_id": 1,
        "variants": [
            {
                "id": 43636,
                "price": 1000,
                "is_enabled": True
            }
        ]
    }
    url = f"https://api.printify.com/v1/shops/{PRINTIFY_SHOP_ID}/products.json"
    response = requests.post(url, headers=get_printify_headers(), data=json.dumps(payload))

    if response.status_code == 200:
        product_data = response.json()
        message = f"Product '{product_data.get('title', 'N/A')}' created successfully! ID: {product_data.get('id', 'N/A')}"
    else:
        message = f"Error creating product: {response.status_code} - {response.text}"
    await update.message.reply_text(message)

# --- AI-Powered Features (OpenAI GPT) ---

async def generate_ai_response(prompt: str) -> str:
    """Generate an AI response using OpenAI GPT."""
    try:
        response = openai.chat.completions.create(
            model="gpt-4.1-mini", # Using a smaller, faster model for general replies
            messages=[
                {"role": "system", "content": "You are Durfal Coffee Shop's friendly AI assistant. Provide helpful and concise information about the coffee shop, its products, hours, and ordering process. Be polite and engaging. If a question is complex or requires human intervention, suggest escalating to the owner."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Error generating AI response: {e}")
        return "I'm sorry, I'm having trouble generating a response right now. Please try again later."

async def auto_reply(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Auto-reply to messages using AI."""
    if update.message.text:
        user_message = update.message.text
        ai_response = await generate_ai_response(user_message)
        await update.message.reply_text(ai_response)

async def summarize_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Summarize a replied message using OpenAI GPT."""
    if update.message.reply_to_message and update.message.reply_to_message.text:
        original_text = update.message.reply_to_message.text
        prompt = f"Please summarize the following text concisely: {original_text}"
        summary = await generate_ai_response(prompt)
        await update.message.reply_text(f"*Summary:*\n{summary}", parse_mode="Markdown")
    else:
        await update.message.reply_text("Please reply to a message to summarize it.")

async def generate_caption(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Generate a social media caption for a product using AI."""
    if not context.args:
        await update.message.reply_text("Usage: /caption [product name]")
        return

    product_name = " ".join(context.args)
    prompt = f"Generate a catchy and engaging social media caption for a coffee shop product named '{product_name}'. Include relevant emojis and a call to action."
    caption = await generate_ai_response(prompt)
    await update.message.reply_text(f"*Social Media Caption:*\n{caption}", parse_mode="Markdown")

async def generate_hashtags(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Generate relevant hashtags for a given niche using AI."""
    if not context.args:
        await update.message.reply_text("Usage: /hashtags [niche]")
        return

    niche = " ".join(context.args)
    prompt = f"Generate a list of 10-15 relevant and popular hashtags for the niche: '{niche}'."
    hashtags = await generate_ai_response(prompt)
    await update.message.reply_text(f"*Generated Hashtags:*\n{hashtags}", parse_mode="Markdown")

# --- Priority Inbox ---

# In a real application, you'd store these in a database.
# For this example, we'll use a simple in-memory dictionary.
priority_messages = {}

async def priority_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Mark a message as important."""
    if update.message.reply_to_message:
        original_message = update.message.reply_to_message
        chat_id = original_message.chat_id
        message_id = original_message.message_id
        sender = original_message.from_user.full_name
        text = original_message.text

        if chat_id not in priority_messages:
            priority_messages[chat_id] = []
        priority_messages[chat_id].append({
            "message_id": message_id,
            "sender": sender,
            "text": text
        })
        await update.message.reply_text(f"Message from {sender} marked as important!")
        # In a real scenario, you might also notify the owner here.
    else:
        await update.message.reply_text("Please reply to a message to mark it as important.")

# --- Main Bot Logic ---

def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Command Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("shopinfo", shop_info))
    application.add_handler(CommandHandler("products", products))
    application.add_handler(CommandHandler("orders", orders))
    application.add_handler(CommandHandler("createproduct", create_product))
    application.add_handler(CommandHandler("summarize", summarize_message))
    application.add_handler(CommandHandler("caption", generate_caption))
    application.add_handler(CommandHandler("hashtags", generate_hashtags))
    application.add_handler(CommandHandler("priority", priority_message))

    # Message Handler for AI auto-reply
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_reply))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
