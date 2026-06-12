import json
from sqlalchemy.orm import Session
from .database import engine, Base, SessionLocal
from . import models

# Ensure tables are created
Base.metadata.create_all(bind=engine)

def seed_db():
    db = SessionLocal()
    try:
        # Check if database is already seeded
        if db.query(models.Track).count() > 0:
            print("Database already seeded. Skipping...")
            return
            
        print("Seeding database...")
        
        # 1. SOFTWARE DEVELOPMENT TRACK
        dev_track = models.Track(
            name="Software Development",
            description="Master full-stack software engineering from HTML/CSS to database design, backend services, and cloud deployment."
        )
        db.add(dev_track)
        db.flush()  # to get the track id
        
        # Modules for Software Dev
        dev_m1 = models.Module(track_id=dev_track.id, name="Web Development Foundations", order_index=1)
        dev_m2 = models.Module(track_id=dev_track.id, name="Backend API Architecture", order_index=2)
        dev_m3 = models.Module(track_id=dev_track.id, name="Production Deployment", order_index=3)
        db.add_all([dev_m1, dev_m2, dev_m3])
        db.flush()
        
        # Lessons for dev_m1
        dev_m1_l = [
            models.Lesson(module_id=dev_m1.id, name="HTML5 Semantic Structure", content="Learn how to structure web pages using HTML5 elements like header, nav, main, section, and article. Semantic HTML improves SEO and accessibility.", order_index=1),
            models.Lesson(module_id=dev_m1.id, name="CSS CSS Grid & Flexbox Layouts", content="Master CSS layout engines. Flexbox for one-dimensional layouts and CSS Grid for two-dimensional grids. Understand aligning and nesting.", order_index=2),
            models.Lesson(module_id=dev_m1.id, name="JavaScript Modern Syntax & ES6+", content="Discover arrow functions, destructuring, template literals, spread operators, and array helper methods (map, filter, reduce).", order_index=3),
            models.Lesson(module_id=dev_m1.id, name="DOM Manipulation & Event Loop", content="Interact with the DOM programmatically. Attach event listeners, traverse elements, dynamically alter styles, and understand how JS handles async tasks.", order_index=4),
            models.Lesson(module_id=dev_m1.id, name="Fetching APIs with Fetch & Axios", content="Connect frontend to backend. Learn fetch operations, Handling promises, HTTP methods (GET, POST, PUT, DELETE), and try-catch error handling.", order_index=5),
        ]
        db.add_all(dev_m1_l)
        
        # Quiz for dev_m1
        dev_m1_q = models.Quiz(
            module_id=dev_m1.id,
            question_json=json.dumps([
                {"id": 1, "question": "Which HTML5 tag is used to define the main content area?", "options": ["<content>", "<main>", "<section-main>", "<body>"], "correct_option_index": 1},
                {"id": 2, "question": "Which CSS property establishes a grid container?", "options": ["display: flex", "grid-template: columns", "display: grid", "layout: grid"], "correct_option_index": 2},
                {"id": 3, "question": "What does ES6 destructuring allow you to do?", "options": ["Delete variables", "Unpack values from arrays or properties from objects into distinct variables", "Convert JSON to JS objects", "Compile JS files"], "correct_option_index": 1},
                {"id": 4, "question": "Which method is used to register an event handler on the DOM?", "options": ["addEventListener()", "bindEvent()", "listenTo()", "onEvent()"], "correct_option_index": 0},
                {"id": 5, "question": "What HTTP method is typically used to create a new resource?", "options": ["GET", "PUT", "DELETE", "POST"], "correct_option_index": 3}
            ])
        )
        db.add(dev_m1_q)
        
        # Lessons for dev_m2
        dev_m2_l = [
            models.Lesson(module_id=dev_m2.id, name="Intro to Relational Databases & SQL", content="Understand SQL databases, tables, columns, primary & foreign keys. Learn standard queries: SELECT, INSERT, UPDATE, JOIN.", order_index=1),
            models.Lesson(module_id=dev_m2.id, name="REST API Constraints & Best Practices", content="Review statelessness, client-server separation, uniform interface, resource naming conventions, and HTTP response codes (200, 201, 400, 404, 500).", order_index=2),
            models.Lesson(module_id=dev_m2.id, name="FastAPI Fundamentals", content="Introduction to FastAPI. Writing path operations, using query/path parameters, and defining request validation using Pydantic.", order_index=3),
            models.Lesson(module_id=dev_m2.id, name="SQLAlchemy ORM Integration", content="Connect FastAPI to a relational database using SQLAlchemy. Create models, configure the session maker, and perform CRUD operations.", order_index=4),
            models.Lesson(module_id=dev_m2.id, name="JWT-Based User Authentication", content="Secure APIs with JSON Web Tokens (JWT). Hash passwords, verify user credentials, issue tokens, and implement dependency injection for user auth.", order_index=5),
        ]
        db.add_all(dev_m2_l)
        
        # Quiz for dev_m2
        dev_m2_q = models.Quiz(
            module_id=dev_m2.id,
            question_json=json.dumps([
                {"id": 1, "question": "What does a foreign key enforce?", "options": ["Primary index speeds", "Referential integrity between tables", "Unique column constraints", "Automatic null checks"], "correct_option_index": 1},
                {"id": 2, "question": "Which HTTP response code corresponds to 'Unauthorized'?", "options": ["400", "401", "403", "404"], "correct_option_index": 1},
                {"id": 3, "question": "What does FastAPI use Pydantic for?", "options": ["Database migrations", "HTML rendering", "Data validation and serialization", "Thread pooling"], "correct_option_index": 2},
                {"id": 4, "question": "What is an ORM?", "options": ["Online Resource Manager", "Object-Relational Mapping", "Optimal Routing Model", "Object Reader Module"], "correct_option_index": 1},
                {"id": 5, "question": "Where is a JWT typically stored or sent in API requests?", "options": ["Authorization header as Bearer token", "Query string parameter", "Cookie values only", "Inside JSON payload only"], "correct_option_index": 0}
            ])
        )
        db.add(dev_m2_q)
        
        # Lessons for dev_m3
        dev_m3_l = [
            models.Lesson(module_id=dev_m3.id, name="Version Control with Git", content="Initialize git, commit, branch, merge, resolve conflicts, and push to GitHub/GitLab to manage project source code.", order_index=1),
            models.Lesson(module_id=dev_m3.id, name="Containerization with Docker", content="Understand containers vs VMs. Write a Dockerfile, build images, run containers locally, and define multi-container apps with Docker Compose.", order_index=2),
            models.Lesson(module_id=dev_m3.id, name="CI/CD Pipelines", content="Automate testing and deployment. Configure GitHub Actions or GitLab CI to run tests and build Docker images automatically on push.", order_index=3),
            models.Lesson(module_id=dev_m3.id, name="Cloud Server Hosting", content="Learn to deploy your backend to cloud platforms (AWS, Render, Heroku). Understand environment variables, port binding, and logging.", order_index=4),
            models.Lesson(module_id=dev_m3.id, name="Monitoring & Security Audits", content="Configure healthcheck endpoints, read server application logs, analyze load, and set up basic SSL certificates for secure HTTPS routing.", order_index=5),
        ]
        db.add_all(dev_m3_l)
        
        # Quiz for dev_m3
        dev_m3_q = models.Quiz(
            module_id=dev_m3.id,
            question_json=json.dumps([
                {"id": 1, "question": "Which command saves staging changes locally in Git?", "options": ["git push", "git save", "git commit", "git checkout"], "correct_option_index": 2},
                {"id": 2, "question": "What is defined inside a Dockerfile?", "options": ["Database queries", "Instructions to build a container image", "Git commits history", "Server routing table"], "correct_option_index": 1},
                {"id": 3, "question": "What is the primary benefit of CI/CD?", "options": ["Saves hosting costs", "Automates testing and deployment steps", "Generates sample codes", "Provides secure firewalls"], "correct_option_index": 1},
                {"id": 4, "question": "Why shouldn't secrets (like passwords) be committed to GitHub?", "options": ["They take up too much disk space", "GitHub will reject them automatically", "They are visible to anyone and represent a massive security breach", "They slow down Git commits"], "correct_option_index": 2},
                {"id": 5, "question": "What is HTTPS port number by default?", "options": ["80", "22", "8080", "443"], "correct_option_index": 3}
            ])
        )
        db.add(dev_m3_q)

        # 2. AI AUTOMATION TRACK
        ai_auto_track = models.Track(
            name="AI Automation",
            description="Learn how to build intelligent automated systems using integration platforms, custom LLM agents, and code interfaces."
        )
        db.add(ai_auto_track)
        db.flush()
        
        ai_auto_m1 = models.Module(track_id=ai_auto_track.id, name="No-Code & Low-Code Workflows", order_index=1)
        ai_auto_m2 = models.Module(track_id=ai_auto_track.id, name="Custom GPTs & Prompting API", order_index=2)
        ai_auto_m3 = models.Module(track_id=ai_auto_track.id, name="Autonomous Agent Networks", order_index=3)
        db.add_all([ai_auto_m1, ai_auto_m2, ai_auto_m3])
        db.flush()
        
        ai_auto_m1_l = [
            models.Lesson(module_id=ai_auto_m1.id, name="Intro to Workflow Integration", content="Learn how automation saves hours by connecting apps. Understand Triggers and Actions structure.", order_index=1),
            models.Lesson(module_id=ai_auto_m1.id, name="Zapier & Make Fundamentals", content="Build triggers, filters, and multi-step zaps to transfer data between platforms like Gmail, Slack, and Google Sheets.", order_index=2),
            models.Lesson(module_id=ai_auto_m1.id, name="Webhooks & Custom Requests", content="When pre-built integrations fail, configure webhooks to receive payloads or make custom REST API requests to send data.", order_index=3),
            models.Lesson(module_id=ai_auto_m1.id, name="Parsing Data & Formatting", content="Extract specific text from complex structures using regex, text formatting modules, and spreadsheet-like formulas in workflows.", order_index=4),
            models.Lesson(module_id=ai_auto_m1.id, name="Error Handling & Retries", content="Configure backup paths and automated retries to handle rate limits, network outages, and faulty payloads without stopping workflows.", order_index=5),
        ]
        db.add_all(ai_auto_m1_l)
        
        ai_auto_m1_q = models.Quiz(
            module_id=ai_auto_m1.id,
            question_json=json.dumps([
                {"id": 1, "question": "What triggers a workflow?", "options": ["An action", "A webhook or event trigger", "A manual script build", "An database migration"], "correct_option_index": 1},
                {"id": 2, "question": "What is Make (formerly Integromat) famous for?", "options": ["Compiling C++ code", "Visual multi-step integration scenarios", "Image generation", "Serving static HTML file"], "correct_option_index": 1},
                {"id": 3, "question": "What is a Webhook?", "options": ["A JavaScript hook used for hooks in React", "A method for sending real-time data from one application to another upon occurrence of an event", "A web design template", "A firewall router"], "correct_option_index": 1},
                {"id": 4, "question": "Which tool extracts custom patterns from email text?", "options": ["SQL Join", "Regular Expressions (Regex)", "Base64 Encoder", "Binary search"], "correct_option_index": 1},
                {"id": 5, "question": "What is a rate limit?", "options": ["Max database size", "Restriction on the number of API requests allowed in a time frame", "Speed of CPU cycles", "Internet bandwidth limits"], "correct_option_index": 1}
            ])
        )
        db.add(ai_auto_m1_q)

        # Let's seed module 2 and 3 for AI Automation
        ai_auto_m2_l = [
            models.Lesson(module_id=ai_auto_m2.id, name="Understanding Large Language Models", content="Introduction to LLMs. Learn how text prediction, context windows, and tokens construct responses.", order_index=1),
            models.Lesson(module_id=ai_auto_m2.id, name="Advanced Prompt Engineering", content="Master Few-Shot, Chain-of-Thought, and system instructions to guide model behaviors precisely.", order_index=2),
            models.Lesson(module_id=ai_auto_m2.id, name="Building Custom GPTs", content="Configure custom GPTs with files (knowledge base), instructions, and external API schemas (actions).", order_index=3),
            models.Lesson(module_id=ai_auto_m2.id, name="OpenAI Assistants API", content="Use the API to build custom stateful threads, run code interpreters, and call functions programmatically.", order_index=4),
            models.Lesson(module_id=ai_auto_m2.id, name="Function Calling in AI Applications", content="Connect LLMs to database write/read queries by teaching them to output structured JSON arguments for functions.", order_index=5),
        ]
        db.add_all(ai_auto_m2_l)
        
        ai_auto_m2_q = models.Quiz(
            module_id=ai_auto_m2.id,
            question_json=json.dumps([
                {"id": 1, "question": "What is a context window?", "options": ["Size of the browser window", "Amount of text/tokens the LLM can consider in a single prompt transaction", "Windows operating system config", "Time limit of server session"], "correct_option_index": 1},
                {"id": 2, "question": "What does Chain-of-Thought prompting do?", "options": ["Saves API tokens", "Encourages the model to output its step-by-step reasoning process", "Forces the model to respond in code", "Speeds up response delivery time"], "correct_option_index": 1},
                {"id": 3, "question": "What are actions in Custom GPTs?", "options": ["Keyboard shortcuts", "Integrations that connect the GPT to third-party APIs", "Mouse animation triggers", "Custom CSS buttons"], "correct_option_index": 1},
                {"id": 4, "question": "Which Assistants API tool processes and tests code snippets?", "options": ["File Search", "Code Interpreter", "Vector Store", "Token Optimizer"], "correct_option_index": 1},
                {"id": 5, "question": "How does Function Calling work?", "options": ["The LLM runs Python scripts internally", "The LLM outputs a structured JSON telling your code which function to call with what arguments", "The LLM connects to DB directly", "The LLM updates the CSS style sheets"], "correct_option_index": 1}
            ])
        )
        db.add(ai_auto_m2_q)

        ai_auto_m3_l = [
            models.Lesson(module_id=ai_auto_m3.id, name="Introduction to CrewAI & LangChain", content="Learn multi-agent concepts. Define roles, goals, and backstories for cooperative agents.", order_index=1),
            models.Lesson(module_id=ai_auto_m3.id, name="Agent Tools & Capabilities", content="Equip agents with file reading, Google search, and math calculations tools so they search the web or edit files.", order_index=2),
            models.Lesson(module_id=ai_auto_m3.id, name="Sequential vs Hierarchical Workflows", content="Learn how tasks pass linearly between agents or are delegated by a manager agent.", order_index=3),
            models.Lesson(module_id=ai_auto_m3.id, name="Memory and Context Storage", content="Establish long-term, short-term, and entity memory systems to maintain task integrity.", order_index=4),
            models.Lesson(module_id=ai_auto_m3.id, name="Deploying Agents in Production", content="Expose agent workflows as REST endpoints in FastAPI and monitor runs using LangSmith or tracer libraries.", order_index=5),
        ]
        # Wait, I noticed I put 'style' instead of 'content' on lesson 3 of ai_auto_m3_l. Let's fix that.
        ai_auto_m3_l[2].content = "Learn how tasks pass linearly between agents or are delegated by a manager agent."
        db.add_all(ai_auto_m3_l)
        
        ai_auto_m3_q = models.Quiz(
            module_id=ai_auto_m3.id,
            question_json=json.dumps([
                {"id": 1, "question": "What is an agent backstory?", "options": ["The history of code development", "A descriptive text that shapes the role, tone, and behavior of the agent", "Database restore files", "Backup files"], "correct_option_index": 1},
                {"id": 2, "question": "How do agents perform actions like web searches?", "options": ["They use specialized tools provided to them by your code", "They browse manually like a human on Google", "They guess the answers", "They edit the HTML page style"], "correct_option_index": 0},
                {"id": 3, "question": "Which workflow relies on a manager agent delegating tasks?", "options": ["Sequential workflow", "Hierarchical workflow", "Iterative database query", "Static route mapping"], "correct_option_index": 1},
                {"id": 4, "question": "What does LangSmith help developers do?", "options": ["Create vectors", "Trace, debug, and monitor agent steps and LLM outputs", "Compile Python script", "Host web servers"], "correct_option_index": 1},
                {"id": 5, "question": "Why is agent memory important?", "options": ["Reduces CPU overheating", "Allows retaining context across multi-step prompts and actions", "Deletes system logs", "Increases network download speed"], "correct_option_index": 1}
            ])
        )
        db.add(ai_auto_m3_q)

        # 3. AI FOUNDATIONS TRACK
        ai_found_track = models.Track(
            name="AI Foundations",
            description="Deep dive into the core mathematics, architectures, and concepts behind modern neural networks and AI models."
        )
        db.add(ai_found_track)
        db.flush()
        
        ai_found_m1 = models.Module(track_id=ai_found_track.id, name="Introduction to Machine Learning", order_index=1)
        ai_found_m2 = models.Module(track_id=ai_found_track.id, name="Deep Learning & Neural Networks", order_index=2)
        ai_found_m3 = models.Module(track_id=ai_found_track.id, name="NLP & Transformer Architectures", order_index=3)
        db.add_all([ai_found_m1, ai_found_m2, ai_found_m3])
        db.flush()
        
        # Modules 1, 2, 3 details for AI Foundations
        ai_found_m1_l = [
            models.Lesson(module_id=ai_found_m1.id, name="AI History & Fundamentals", content="Review the origins of AI, from expert systems to statistical learning models.", order_index=1),
            models.Lesson(module_id=ai_found_m1.id, name="Supervised Learning Principles", content="Understand regression vs classification, labeled data, training/validation sets, and test metrics.", order_index=2),
            models.Lesson(module_id=ai_found_m1.id, name="Unsupervised Learning & Clustering", content="Explore finding patterns in unlabeled data. K-Means, hierarchical clustering, and PCA reduction.", order_index=3),
            models.Lesson(module_id=ai_found_m1.id, name="Bias-Variance Tradeoff", content="Learn how model complexity relates to overfitting and underfitting. Understand regularization techniques.", order_index=4),
            models.Lesson(module_id=ai_found_m1.id, name="Model Evaluation Metrics", content="Learn confusion matrix, precision, recall, F1 score, ROC curves, and MSE (Mean Squared Error).", order_index=5),
        ]
        db.add_all(ai_found_m1_l)
        
        ai_found_m1_q = models.Quiz(
            module_id=ai_found_m1.id,
            question_json=json.dumps([
                {"id": 1, "question": "What is supervised learning?", "options": ["Learning with labeled datasets", "Learning from actions and rewards", "Learning from unlabeled data patterns", "Manual programming of rules"], "correct_option_index": 0},
                {"id": 2, "question": "What occurs during overfitting?", "options": ["The model fails to learn the training data", "The model learns training data perfectly but performs poorly on new test data", "The database gets full", "The server crashes"], "correct_option_index": 1},
                {"id": 3, "question": "Which metric evaluates classification models?", "options": ["MSE", "Precision & Recall", "R-squared", "MAE"], "correct_option_index": 1},
                {"id": 4, "question": "What is K-Means?", "options": ["An activation function", "An unsupervised clustering algorithm", "A deep learning framework", "A gradient descent tool"], "correct_option_index": 1},
                {"id": 5, "question": "What does a high bias indicate?", "options": ["Overfitting", "Underfitting", "High accuracy", "Ideal learning"], "correct_option_index": 1}
            ])
        )
        db.add(ai_found_m1_q)

        # To keep it quick and compile-safe, let's also fill in the remaining 2 modules for AI Foundations, and the AI Content Creation track.
        # AI Foundations M2 & M3
        ai_found_m2_l = [
            models.Lesson(module_id=ai_found_m2.id, name="The Artificial Neuron (Perceptron)", content="Understand inputs, weights, bias, activation functions (ReLU, Sigmoid), and output.", order_index=1),
            models.Lesson(module_id=ai_found_m2.id, name="Multi-Layer Perceptrons & Layers", content="Understand hidden layers, feedforward passes, and how deep structures capture non-linear relationships.", order_index=2),
            models.Lesson(module_id=ai_found_m2.id, name="Backpropagation & Gradient Descent", content="How weights adjust. Calculatng loss derivatives and using backpropagation to update parameters.", order_index=3),
            models.Lesson(module_id=ai_found_m2.id, name="Convolutional Neural Networks (CNNs)", content="Study local receptive fields, filters, kernels, pooling, and strides optimized for computer vision.", order_index=4),
            models.Lesson(module_id=ai_found_m2.id, name="Recurrent Neural Networks (RNNs)", content="Examine models with feedback loops for sequence and time-series data. Understand vanishing gradients.", order_index=5),
        ]
        db.add_all(ai_found_m2_l)
        
        ai_found_m2_q = models.Quiz(
            module_id=ai_found_m2.id,
            question_json=json.dumps([
                {"id": 1, "question": "Which function introduces non-linearity in modern neural networks?", "options": ["Linear equation", "ReLU (Rectified Linear Unit)", "Identity mapping", "Matrix multiplication"], "correct_option_index": 1},
                {"id": 2, "question": "What is backpropagation used for?", "options": ["Feeding inputs forward", "Calculating gradients to update weights in neural networks", "Exporting model file", "Loading web pages"], "correct_option_index": 1},
                {"id": 3, "question": "Which architecture excels at analyzing image grids?", "options": ["RNN", "MLP", "CNN", "Linear Regression"], "correct_option_index": 2},
                {"id": 4, "question": "What problem do LSTMs solve in sequence models?", "options": ["Loss optimization limits", "Vanishing and exploding gradients in standard RNNs", "Slow image loading", "SQL injection risks"], "correct_option_index": 1},
                {"id": 5, "question": "What is a weight in neural networks?", "options": ["File size of model", "Parameter determining the strength of connection between neurons", "Number of training loops", "CPU performance factor"], "correct_option_index": 1}
            ])
        )
        db.add(ai_found_m2_q)

        ai_found_m3_l = [
            models.Lesson(module_id=ai_found_m3.id, name="Text Tokenization & Embeddings", content="Convert letters to numbers. Tokenization, vocabulary sizes, and high-dimensional semantic spaces.", order_index=1),
            models.Lesson(module_id=ai_found_m3.id, name="The Attention Mechanism", content="Understand how models link words across context. Key, Query, and Value matrices.", order_index=2),
            models.Lesson(module_id=ai_found_m3.id, name="Transformer Architecture", content="Break down the encoder-decoder framework. Learn how positional encoding replaces recurrence.", order_index=3),
            models.Lesson(module_id=ai_found_m3.id, name="Pre-training vs Fine-tuning", content="Study self-supervised learning on billions of pages compared to target fine-tuning on clean datasets.", order_index=4),
            models.Lesson(module_id=ai_found_m3.id, name="RLHF (Reinforcement Learning)", content="Aligning models with human values. Reward models, preference datasets, and PPO algorithms.", order_index=5),
        ]
        db.add_all(ai_found_m3_l)
        
        ai_found_m3_q = models.Quiz(
            module_id=ai_found_m3.id,
            question_json=json.dumps([
                {"id": 1, "question": "What does a word embedding capture?", "options": ["Font sizes", "Semantic and syntactic meanings of words in a vector space", "Page numbers of document", "Storage file formats"], "correct_option_index": 1},
                {"id": 2, "question": "Which mechanism enables transformers to parallelize text processing?", "options": ["Recurrence loops", "Self-Attention mechanism", "Linear arrays", "Caching files"], "correct_option_index": 1},
                {"id": 3, "question": "Why is Positional Encoding necessary in Transformers?", "options": ["To index databases", "To preserve the order of words without sequential recurrence", "To compile CSS elements", "To secure API keys"], "correct_option_index": 1},
                {"id": 4, "question": "What does RLHF stand for?", "options": ["Reinforcement Learning from Human Feedback", "Rapid Logic Heuristics Framework", "Relational Logic Hierarchy Function", "Reverse Local Hybrid Formatting"], "correct_option_index": 0},
                {"id": 5, "question": "What is fine-tuning?", "options": ["Improving audio speaker quality", "Adapting a pre-trained model to a specific task using a smaller dataset", "Clearing computer history", "Writing system code"], "correct_option_index": 1}
            ])
        )
        db.add(ai_found_m3_q)


        # 4. AI CONTENT CREATION TRACK
        ai_content_track = models.Track(
            name="AI Content Creation",
            description="Explore generative AI tools to create high-quality graphics, copywriting, clone voices, and generate videos."
        )
        db.add(ai_content_track)
        db.flush()
        
        ai_content_m1 = models.Module(track_id=ai_content_track.id, name="AI Art & Visual Assets", order_index=1)
        ai_content_m2 = models.Module(track_id=ai_content_track.id, name="AI Copywriting & Strategy", order_index=2)
        ai_content_m3 = models.Module(track_id=ai_content_track.id, name="AI Video & Audio Production", order_index=3)
        db.add_all([ai_content_m1, ai_content_m2, ai_content_m3])
        db.flush()
        
        # AI Content Creation M1, M2, M3
        ai_content_m1_l = [
            models.Lesson(module_id=ai_content_m1.id, name="Generative Image Models", content="Intro to Stable Diffusion and Midjourney. Learn how models noise and de-noise to shape images.", order_index=1),
            models.Lesson(module_id=ai_content_m1.id, name="Prompting Visual Accents", content="Master variables: lighting, cameras, styles, resolutions, and negative prompts.", order_index=2),
            models.Lesson(module_id=ai_content_m1.id, name="Consistent Characters", content="Create consistent models or avatars across different backgrounds using seeds and reference images.", order_index=3),
            models.Lesson(module_id=ai_content_m1.id, name="Inpainting & Outpainting", content="Use AI brushes to modify specific parts of an image or expand bounds beyond boundaries.", order_index=4),
            models.Lesson(module_id=ai_content_m1.id, name="Upscaling & Final Delivery", content="Enhance resolution, fix details (hands/faces), and export files for marketing materials.", order_index=5),
        ]
        db.add_all(ai_content_m1_l)
        
        ai_content_m1_q = models.Quiz(
            module_id=ai_content_m1.id,
            question_json=json.dumps([
                {"id": 1, "question": "What method do Stable Diffusion models use to generate images?", "options": ["Vector plotting", "Denoising diffusion", "Recursive sorting", "Random pixel selection"], "correct_option_index": 1},
                {"id": 2, "question": "What does a negative prompt specify?", "options": ["Critical remarks on the user", "What elements to exclude or avoid in the generated image", "Dark lighting parameters", "Unused image sizes"], "correct_option_index": 1},
                {"id": 3, "question": "What helps keep character consistency in Midjourney?", "options": ["Character references (--cref) and seeds", "Changing text prompts entirely", "Using different aspect ratios", "Uploading empty canvases"], "correct_option_index": 0},
                {"id": 4, "question": "What is inpainting?", "options": ["Coloring within physical borders", "Replacing or editing a specific masked area within an existing image", "Deleting the image file", "Adding borders on websites"], "correct_option_index": 1},
                {"id": 5, "question": "What is the purpose of upscaling?", "options": ["Reducing database sizes", "Increasing image resolution and enhancing micro-details", "Converting PNG to PDF only", "Changing image hue"], "correct_option_index": 1}
            ])
        )
        db.add(ai_content_m1_q)

        ai_content_m2_l = [
            models.Lesson(module_id=ai_content_m2.id, name="AI Tone & Voice Calibration", content="Adjust prompts to mimic specific brand tones (professional, witty, casual).", order_index=1),
            models.Lesson(module_id=ai_content_m2.id, name="Short-Form Social Writing", content="Write engaging Hooks, threads, and ad copy optimized for high click-through rates.", order_index=2),
            models.Lesson(module_id=ai_content_m2.id, name="Long-Form Editing Workflows", content="Co-write articles or blogs with AI by generating detailed outlines first, then editing subsections.", order_index=3),
            models.Lesson(module_id=ai_content_m2.id, name="SEO Optimization with AI", content="Find search terms, structure headlines, draft meta details, and analyze readability checks.", order_index=4),
            models.Lesson(module_id=ai_content_m2.id, name="Content Fact-Checking", content="Combating hallucination. Setup cross-referencing prompts and verify quotes and statistics.", order_index=5),
        ]
        db.add_all(ai_content_m2_l)
        
        ai_content_m2_q = models.Quiz(
            module_id=ai_content_m2.id,
            question_json=json.dumps([
                {"id": 1, "question": "How do you avoid robotic tone in AI writing?", "options": ["By outputting more adjectives", "By feeding brand voice guidelines and custom style examples", "By deleting commas", "By using all-caps text"], "correct_option_index": 1},
                {"id": 2, "question": "Which copywriting structure is commonly used for ads?", "options": ["AIDA (Attention, Interest, Desire, Action)", "SQL syntax", "Binary search", "Recursive division"], "correct_option_index": 0},
                {"id": 3, "question": "What is model hallucination?", "options": ["Screen flicker error", "When an AI model invents false facts with high confidence", "A system memory leak", "An API timeout"], "correct_option_index": 1},
                {"id": 4, "question": "Why generate outlines first for long articles?", "options": ["To avoid prompt size limits and preserve logical structure flow", "Outlines are the only text read", "Saves CSS space", "Reduces image files"], "correct_option_index": 0},
                {"id": 5, "question": "How do you verify AI facts?", "options": ["Trust them completely", "Cross-reference with reputable, primary sources", "Generate another prompt asking if it is true", "Assume they are always false"], "correct_option_index": 1}
            ])
        )
        db.add(ai_content_m2_q)

        ai_content_m3_l = [
            models.Lesson(module_id=ai_content_m3.id, name="Text-to-Speech & Voice Cloning", content="Clone voices securely using ElevenLabs or open-source libraries. Adjust pacing, emotion, and pauses.", order_index=1),
            models.Lesson(module_id=ai_content_m3.id, name="AI Avatar Animations", content="Animate still portraits or render text scripts through custom virtual avatars (HeyGen, Synthesia).", order_index=2),
            models.Lesson(module_id=ai_content_m3.id, name="B-Roll & Video Generation", content="Generate short videoclips from prompts using Runway Gen-2 or Pika Labs.", order_index=3),
            models.Lesson(module_id=ai_content_m3.id, name="Audio Cleaning and Mastery", content="Remove static noise, equalize voices, and align background soundtracks automatically.", order_index=4),
            models.Lesson(module_id=ai_content_m3.id, name="Editing & Putting It Together", content="Stitch video clips, sync voice tracks, overlay captions, and assemble final videos.", order_index=5),
        ]
        db.add_all(ai_content_m3_l)
        
        ai_content_m3_q = models.Quiz(
            module_id=ai_content_m3.id,
            question_json=json.dumps([
                {"id": 1, "question": "Which platform is famous for high-quality voice cloning?", "options": ["ElevenLabs", "Midjourney", "Zapier", "FastAPI"], "correct_option_index": 0},
                {"id": 2, "question": "What is an AI Avatar tool like HeyGen used for?", "options": ["Writing backend databases", "Creating speaking videos from avatars using text scripts", "Coloring image layers", "Deploying clouds"], "correct_option_index": 1},
                {"id": 3, "question": "Which tool generates high-quality video clips from text?", "options": ["Docker", "Runway Gen-2", "Pydantic", "SQLAlchemy"], "correct_option_index": 1},
                {"id": 4, "question": "What does audio cleaning achieve?", "options": ["Removes background hums and masters speech clarity", "Deletes voice logs", "Speeds up download speed", "Converts mp3 to png"], "correct_option_index": 0},
                {"id": 5, "question": "What is the final step in video generation workflows?", "options": ["Deleting the files", "Merging clips, synchronization, visual correction, and final export", "Enabling SQLite connection", "Writing CSS stylesheet"], "correct_option_index": 1}
            ])
        )
        db.add(ai_content_m3_q)

        db.commit()
        print("Database seeding completed successfully!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
