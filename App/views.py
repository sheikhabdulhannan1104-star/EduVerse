from datetime import datetime
from django.contrib import messages
from django.http import HttpResponseRedirect, JsonResponse, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.db.models import Q
from App.forms import LoginForm, RegisterForm
from App.models import Consultation, Event, Notification, Semester, Subject, Teacher, UserProfile, ChatBot
from django.contrib.auth import authenticate,login,logout
from django.shortcuts import render, redirect
from .forms import ProfileUpdateForm, check_password
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.conf import settings
from datetime import datetime
import logging
import os
import threading

try:
    from langchain_community.llms import Ollama
except Exception:  # pragma: no cover
    Ollama = None

try:
    import chromadb
    from chromadb.utils import embedding_functions
except Exception:  # pragma: no cover
    chromadb = None
    embedding_functions = None
import re

logger = logging.getLogger(__name__)

_AI_INIT_LOCK = threading.Lock()
_AI_READY = False

# Health check endpoint for Railway/cloud platforms
def health_check(request):
    """Simple health check endpoint that responds quickly without database queries"""
    return HttpResponse("OK", status=200, content_type="text/plain")

# Root endpoint for Railway health checks
def root_health(request):
    """Root endpoint that can be used for health checks"""
    return HttpResponse("EduVerse API is running", status=200, content_type="text/plain")

# Function to extract text from a .docx file
def extract_text_from_docx(file_path):
    with open(file_path, 'r') as file:
        text = file.read()
    return text
def extract_text_for_road_map(file_path):
    with open(file_path, 'r') as file:
        text = file.read()
    return text

# Extract Q&A pairs from document
def extract_qa_pairs(text):
    qa_pairs = []
    pattern = r'(Q\d+\.\s*[^\n?]+\??)(.*?)(?=Q\d+\.|\Z)'
    matches = re.findall(pattern, text, re.DOTALL)
    
    for match in matches:
        question = match[0].strip()
        answer = match[1].split('A:', 1)[-1].strip()
        qa_pairs.append((question, answer))
    return qa_pairs


def _ai_available():
    # Only need ChromaDB for embeddings, Ollama is optional (can use default embeddings)
    return chromadb is not None


def _get_cs_qa_path():
    return os.path.join(settings.BASE_DIR, "cs_qa.txt")


def _get_chroma_path():
    return os.path.join(settings.BASE_DIR, "chroma_db")


def _get_chroma_collection():
    if chromadb is None:
        raise RuntimeError("ChromaDB is not installed")

    client = chromadb.PersistentClient(path=_get_chroma_path())
    
    # Check if Ollama is available for embeddings
    ollama_base_url = os.getenv("OLLAMA_BASE_URL") or os.getenv("OLLAMA_HOST")
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    
    ollama_available = False
    if ollama_base_url:
        ollama_available = True
    else:
        # Test if local Ollama is running
        try:
            import requests
            test_url = "http://localhost:11434/api/tags"
            requests.get(test_url, timeout=1)
            ollama_available = True
        except:
            ollama_available = False
    
    # Use different collection names based on embedding type to avoid conflicts
    collection_name = "cs_faq_default" if not ollama_available else "cs_faq"
    
    # If Ollama is available, use Ollama embeddings
    if ollama_available and embedding_functions:
        try:
            embed_kwargs = {"model_name": os.getenv("AVATAR_EMBED_MODEL", "nomic-embed-text")}
            if ollama_base_url:
                embed_kwargs["url"] = ollama_base_url
            ollama_ef = embedding_functions.OllamaEmbeddingFunction(**embed_kwargs)
            return client.get_or_create_collection(name="cs_faq", embedding_function=ollama_ef)
        except Exception as e:
            logger.warning(f"Ollama embeddings failed, using default: {e}")
            ollama_available = False
    
    # Use default embedding function (works without Ollama)
    if not ollama_available:
        logger.info("Using default ChromaDB embedding function (Ollama not available)")
        try:
            collection = client.get_or_create_collection(name=collection_name)
            return collection
        except Exception as e:
            logger.warning(f"Error getting/creating collection {collection_name}: {e}, trying to create new one")
            # Try to delete and recreate if there's a conflict
            try:
                client.delete_collection(name=collection_name)
            except:
                pass
            collection = client.create_collection(name=collection_name)
            return collection
    
    # Fallback to default
    try:
        return client.get_or_create_collection(name=collection_name)
    except Exception as e:
        logger.warning(f"Error with collection, using default: {e}")
        # Force use default embeddings
        try:
            client.delete_collection(name="cs_faq")
        except:
            pass
        return client.create_collection(name=collection_name)


def _ensure_ai_ready():
    """
    Lazily initialize the Chroma collection.

    Important: don't run Ollama/Chroma embedding at import-time; Django imports
    views during `migrate`, `collectstatic`, etc.
    """
    global _AI_READY

    if not _ai_available():
        return False
    
    # ChromaDB is available, we can proceed (embeddings will use default if Ollama not available)

    with _AI_INIT_LOCK:
        try:
            collection = _get_chroma_collection()
            count = collection.count()
            logger.info(f"ChromaDB collection has {count} items")
            
            # Always check if collection is empty, even if _AI_READY is True
            # This handles cases where the database was cleared or reset
            if count == 0:
                logger.info("ChromaDB collection is empty, populating with Q&A data...")
                
                # Check if cs_qa.txt exists
                cs_qa_path = _get_cs_qa_path()
                if not os.path.exists(cs_qa_path):
                    logger.warning(f"Knowledge base file not found: {cs_qa_path}")
                    # Try alternative path
                    alt_path = os.path.join(settings.BASE_DIR, "Ai", "cs_qa.txt")
                    if os.path.exists(alt_path):
                        cs_qa_path = alt_path
                        logger.info(f"Using alternative path: {alt_path}")
                    else:
                        logger.error("Could not find cs_qa.txt in any location")
                        return False
                
                with open(cs_qa_path, "r", encoding="utf-8") as f:
                    document = f.read()
                qa_pairs = extract_qa_pairs(document)
                
                logger.info(f"Extracted {len(qa_pairs)} Q&A pairs from cs_qa.txt")

                if qa_pairs:
                    ids = [f"id{i}" for i in range(len(qa_pairs))]
                    documents = [q for q, _ in qa_pairs]
                    metadatas = [{"answer": a} for _, a in qa_pairs]

                    # Add documents in batches to avoid memory issues
                    try:
                        collection.add(ids=ids, documents=documents, metadatas=metadatas)
                        logger.info(f"Successfully added {len(qa_pairs)} Q&A pairs to ChromaDB")
                        _AI_READY = True
                        return True
                    except Exception as add_error:
                        # If adding fails (e.g., embedding function issue), try without embeddings
                        logger.warning(f"Failed to add with embeddings: {add_error}, trying without...")
                        # Recreate collection with default embeddings
                        collection_name = collection.name
                        client = chromadb.PersistentClient(path=_get_chroma_path())
                        # Delete old collection and create new one with default embeddings
                        try:
                            client.delete_collection(name=collection_name)
                        except:
                            pass
                        collection = client.create_collection(name=collection_name)
                        collection.add(ids=ids, documents=documents, metadatas=metadatas)
                        logger.info(f"Successfully added {len(qa_pairs)} Q&A pairs using default embeddings")
                        _AI_READY = True
                        return True
                else:
                    logger.warning("No Q&A pairs extracted from cs_qa.txt")
                    return False
            else:
                logger.info(f"ChromaDB collection already has {count} items")
                _AI_READY = True
                return True
        except Exception as e:
            logger.error(f"AI initialization failed: {e}", exc_info=True)
            _AI_READY = False
            return False

# Create retrieval function
def retrieve_answer(query):
    # Check if using OpenRouter - if so, embeddings are optional
    # Default OpenRouter API key (can be overridden by environment variable)
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    
    # Try to get context, but don't fail if Ollama isn't available (when using OpenRouter)
    try:
        if not _ensure_ai_ready():
            if openrouter_api_key:
                # Using OpenRouter - embeddings not available, return empty (will use general knowledge)
                logger.warning("AI not ready, OpenRouter will answer without context")
                return ""
            else:
                # Using Ollama - need full stack
                logger.error("AI not ready and OpenRouter not configured")
                return ""
        
        collection = _get_chroma_collection()
        count = collection.count()
        logger.info(f"Querying ChromaDB collection with {count} items for: {query}")
        
        if count == 0:
            logger.warning("ChromaDB collection is empty, cannot retrieve context")
            return ""
        
        results = collection.query(
            query_texts=[query],
            n_results=3,
            include=["documents", "metadatas", "distances"],
        )

        documents = (results.get("documents") or [[]])[0]
        metadatas = (results.get("metadatas") or [[]])[0]

        if not documents or not metadatas:
            logger.warning(f"No results found for query: {query}")
            return ""

        context = "\n\n".join(
            f"Q: {doc}\nA: {meta.get('answer', '')}" for doc, meta in zip(documents, metadatas)
        )
        logger.info(f"Retrieved {len(documents)} context items for query")
        return context
    except Exception as e:
        if openrouter_api_key:
            # Using OpenRouter - it's OK if embeddings fail
            logger.warning(f"Could not retrieve context: {e}", exc_info=True)
            return ""
        else:
            # Using Ollama - this is a real error
            logger.error(f"Failed to retrieve context: {e}", exc_info=True)
            raise

# Create response generator
def generate_response(query):
    try:
        # Check if OpenRouter is available (doesn't need Ollama)
        # Default OpenRouter API key (can be overridden by environment variable)
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        
        # If using OpenRouter, try to get context but don't fail if embeddings unavailable
        if openrouter_api_key:
            context = retrieve_answer(query)
            if not context:
                context = "General knowledge about computer science and university education."
        else:
            # Using Ollama - need full AI stack
            if not _ensure_ai_ready():
                return "AI is not available. Start Ollama (and install required models) to enable chatbot features, or set OPENROUTER_API_KEY to use cloud AI."
            context = retrieve_answer(query)

        prompt = f"""
You're a university Computer Science department advisor. Answer the student's question
using ONLY the following context. Be precise and factual. If unsure, say you don't know.

Context:
{context}

Question: {query}

Answer in 2-3 sentences max:
"""

        # Support both Ollama and OpenRouter
        ollama_base_url = os.getenv("OLLAMA_BASE_URL") or os.getenv("OLLAMA_HOST")
        # Default OpenRouter API key (can be overridden by environment variable)
        openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        
        # Use OpenRouter if API key is provided (easier, no server needed)
        if openrouter_api_key:
            try:
                import requests
                headers = {
                    "Authorization": f"Bearer {openrouter_api_key}",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": os.getenv("AVATAR_LLM_MODEL", "mistralai/devstral-2512:free"),
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3
                }
                # Add headers for OpenRouter
                headers["HTTP-Referer"] = os.getenv("SITE_URL", "https://eduverse-production-f89c.up.railway.app")
                headers["X-Title"] = "EduVerse Chatbot"
                
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=30
                )
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"].strip()
                else:
                    logger.warning(f"OpenRouter API error: {response.status_code}")
            except Exception as e:
                logger.warning(f"OpenRouter failed, trying Ollama: {e}")
        
        # Fallback to Ollama if OpenRouter not configured
        llm_kwargs = {"model": os.getenv("AVATAR_LLM_MODEL", "llama3.2"), "temperature": 0.3}
        if ollama_base_url:
            llm_kwargs["base_url"] = ollama_base_url

        llm = Ollama(**llm_kwargs)
        response = llm.invoke(prompt)
        return (response or "").strip()
    except Exception as e:
        msg = str(e)
        match = re.search(r'model "([^"]+)" not found', msg) or re.search(r"model '([^']+)' not found", msg)
        if match:
            model_name = match.group(1)
            return (
                f'Ollama model \"{model_name}\" is not installed. '
                f'Run: ollama pull {model_name} (and keep `ollama serve` running).'
            )

        logger.warning("AI generate_response failed: %s", e)
        return "AI is currently unavailable. Please make sure Ollama is installed and running."


def submit_subjects(request):
    if request.method == "POST":
        selected_subjects = request.POST.getlist('subjects')  # list of checked subjects
        
        # Optional: clear previous entries for the user
        AuditSubject.objects.filter(user=request.user).delete()

        # Save new selections with approved=False
        for subject in selected_subjects:
            AuditSubject.objects.create(user=request.user, subject_name=subject, approved=False)
        
        # Redirect back to Audit page or any other page
        return redirect('Audit1')

    # If GET or other, just redirect back
    return redirect('Audit1')
def sample(request):
    return render(request,"sample.html")


def LogoutView(request):
    logout(request)
    request.session.pop("is_guest", None)
    return redirect("prehome")


def Register(request):
    try:
        Rform = RegisterForm()
    except Exception as e:
        logger.error(f"Error creating RegisterForm: {e}")
        return HttpResponse("Error loading registration form. Please try again later.", status=500)
    
    if request.method == 'POST':
        try:
            PostData = request.POST.copy()
            Rform = RegisterForm(PostData, request.FILES)  # Include request.FILES for image uploads
            
            # Check if password and confirm password match
            if PostData.get('password') == PostData.get('confirmpassword'):
                if Rform.is_valid():
                    try:
                        # Save the form without committing to the database
                        user = Rform.save(commit=False)
                        user.username = user.username.lower()
                        user.set_password(PostData['password'])
                        user.save()

                        # Get user type from the form
                        user_type = PostData.get('user_type', 'student')  # Default to 'student'

                        # Save UserProfile
                        profile_image = request.FILES.get('profile_image')
                        profile_kwargs = {
                            "user": user,
                            "user_type": user_type,  # Save user type
                            "department": PostData.get("department", ""),  # Handle missing department
                        }
                        if profile_image:
                            profile_kwargs["profile_image"] = profile_image
                        
                        # Check if UserProfile already exists (shouldn't, but handle gracefully)
                        UserProfile.objects.get_or_create(
                            user=user,
                            defaults=profile_kwargs
                        )

                        # Authenticate and log the user in
                        user = authenticate(request, username=PostData['username'].lower(), password=PostData['password'])
                        if user is not None:
                            login(request, user)
                            request.session.pop("is_guest", None)

                        # Redirect based on user type
                        if user_type == 'student':
                            messages.success(request, 'Registered Successfully')
                            return HttpResponseRedirect('/home/')
                        elif user_type == 'teacher':
                            messages.success(request, 'Registered Successfully')
                            return HttpResponseRedirect('/teacherhome/')

                        messages.success(request, 'Registered Successfully')
                        return HttpResponseRedirect('/home/')  # Default redirect if user type is missing
                    except Exception as e:
                        logger.error(f"Error during user registration: {e}", exc_info=True)
                        messages.error(request, f"An error occurred during registration: {str(e)}", extra_tags='danger')
                else:
                    # Display form errors
                    for field, errors in Rform.errors.items():
                        for error in errors:
                            messages.error(request, f"{field}: {error}", extra_tags='danger')
            else:
                messages.error(request, 'Password and Confirm Password Fields Do Not Match', extra_tags='danger')
        except Exception as e:
            logger.error(f"Error processing registration form: {e}", exc_info=True)
            messages.error(request, "An unexpected error occurred. Please try again.", extra_tags='danger')

    try:
        context = {'Rform': Rform}
        return render(request, "register.html", context)
    except Exception as e:
        logger.error(f"Error rendering register template: {e}", exc_info=True)
        return HttpResponse(f"Error loading page: {str(e)}", status=500)

def Login(request):
    form = LoginForm()
    if request.method == 'POST':
        PostData = request.POST.copy()
        form = LoginForm(PostData)
        if form.is_valid():
            user = authenticate(request, username=PostData['username'].lower(), password=PostData['password'])
            if user is not None:
                login(request, user)
                request.session.pop("is_guest", None)

                default_user_type = "teacher" if Teacher.objects.filter(user=user).exists() else "student"
                user_profile, _ = UserProfile.objects.get_or_create(
                    user=user, defaults={"user_type": default_user_type, "department": ""}
                )

                if user_profile.user_type == 'teacher':
                    return HttpResponseRedirect('/teacherhome/')
                else:
                    return HttpResponseRedirect('/home/')

            else:
                messages.error(request, "Username and Password did not match!", extra_tags='danger')
        else:
            for field, errors in form.errors.items():
                messages.error(request, errors, extra_tags='danger')

    context = {'form': form}
    return render(request, "login.html", context)

def guest_login(request):
    user = authenticate(request, username='guest', password='guest@1234')  # Added request parameter
    if user is not None:
        login(request, user)
        UserProfile.objects.get_or_create(user=user, defaults={"user_type": "student", "department": "Guest"})
        request.session['is_guest'] = True  # THIS IS THE CRUCIAL LINE YOU'RE MISSING
        messages.success(request, "You are now logged in as a Guest.")
        return redirect('/home/')  # Using URL name instead of hardcoded path
    else:
        messages.error(request, "Guest login failed.")
        return redirect('login')
 
def prehome(request):
    try:
        return render(request,'prehome.html')
    except Exception as e:
        logger.error(f"Error rendering prehome template: {e}", exc_info=True)
        # Fallback to simple response
        return HttpResponse(f"<h1>EduVerse</h1><p>Error loading page: {str(e)}</p><a href='/login/'>Login</a>", status=200)

def home(request):
    def parse_time_slot(slot):
        try:
            slot = slot.strip().replace(' to ', ' TO ').replace('TO', ' TO ')
            start_str, end_str = slot.split(' TO ')
            start = datetime.strptime(start_str.strip(), "%I:%M %p").time()
            end = datetime.strptime(end_str.strip(), "%I:%M %p").time()
            return start, end
        except ValueError as e:
            print(f"Error parsing time slot '{slot}': {e}")
            return None, None

    # Handle semester selection
    selected_semester_id = request.GET.get('semester_id')
    semester = None
    ongoing_subjects, upcoming_subjects, all_subjects = [], [], []

    if request.user.is_authenticated and hasattr(request.user, 'userprofile'):
        if selected_semester_id:
            try:
                semester = Semester.objects.get(id=selected_semester_id)
            except Semester.DoesNotExist:
                semester = getattr(request.user.userprofile, 'semester', None)
        else:
            semester = getattr(request.user.userprofile, 'semester', None)

        if semester:
            all_subjects = Subject.objects.filter(semester=semester).order_by('code')
            now = datetime.now().time()
            for subj in all_subjects:
                start, end = parse_time_slot(subj.time_slot)
                if start and end:
                    if start <= now <= end:
                        ongoing_subjects.append(subj)
                    elif now < start:
                        upcoming_subjects.append(subj)
    else:
        # If no semester selected, show all subjects from all semesters
        if selected_semester_id:
            try:
                semester = Semester.objects.get(id=selected_semester_id)
                all_subjects = Subject.objects.filter(semester=semester).order_by('code')
            except Semester.DoesNotExist:
                all_subjects = Subject.objects.all().order_by('semester__number', 'code')
        else:
            all_subjects = Subject.objects.all().order_by('semester__number', 'code')

    # Get all semesters
    semesters = Semester.objects.all()

    # Handle mark as read
    mark_as_read_id = request.GET.get('mark_as_read')
    if mark_as_read_id and request.user.is_authenticated:
        try:
            notif = Notification.objects.get(id=mark_as_read_id)
            if notif.user:  # Personal
                if notif.user == request.user:
                    notif.is_read = True
                    notif.save()
            else:  # General
                notif.read_by.add(request.user)
        except Notification.DoesNotExist:
            pass

        personal_unread = Notification.objects.filter(user=request.user, is_read=False).count()
        general_unread = Notification.objects.filter(user__isnull=True).exclude(read_by=request.user).count()
        unread_count = personal_unread + general_unread

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'unread_count': unread_count})

    # Handle AJAX request for semester change
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'semester': {'number': semester.number} if semester else None,
            'all_subjects': [
                {
                    'name': subj.name,
                    'code': subj.code,
                    'teacher_name': subj.teacher_name,
                    'room_number': subj.room_number,
                    'time_slot': subj.time_slot
                } for subj in all_subjects
            ],
            'ongoing_subjects': [
                {
                    'name': subj.name,
                    'time_slot': subj.time_slot,
                    'teacher_name': subj.teacher_name,
                    'room_number': subj.room_number
                } for subj in ongoing_subjects
            ],
            'upcoming_subjects': [
                {
                    'name': subj.name,
                    'time_slot': subj.time_slot,
                    'teacher_name': subj.teacher_name,
                    'room_number': subj.room_number
                } for subj in upcoming_subjects
            ]
        })

    # Get notifications
    if request.user.is_authenticated:
        general_notifications = Notification.objects.filter(user__isnull=True)
        personal_notifications = Notification.objects.filter(user=request.user)
        notifications = (general_notifications | personal_notifications).order_by('-created_at')
        personal_unread = personal_notifications.filter(is_read=False).count()
        general_unread = general_notifications.exclude(read_by=request.user).count()
        unread_count = personal_unread + general_unread
    else:
        notifications = Notification.objects.filter(user__isnull=True).order_by('-created_at')
        unread_count = 0

    return render(request, 'home.html', {
        'semester': semester,
        'selected_semester_id': selected_semester_id,
        'semesters': semesters,
        'ongoing_subjects': ongoing_subjects,
        'upcoming_subjects': upcoming_subjects,
        'all_subjects': all_subjects,
        'notifications': notifications,
        'unread_count': unread_count,
    })




# Define the view for roadmap generation
import os
from django.conf import settings
import ollama
import logging

logger = logging.getLogger(__name__)

def Roadmap(request):
    roadmap_html = ""
    try:
        # Determine the correct file path
        file_path = os.path.join(settings.BASE_DIR, 'roadMap.txt')
        
        if not os.path.exists(file_path):
            roadmap_html = "<div class='alert alert-warning'><p>Roadmap data file not found. Please contact administrator.</p></div>"
        else:
            with open(file_path, 'r') as file:
                doc_text = file.read()
            
            # Construct the prompt
            query = """Create a roadmap of courses for each semester. there are total 8 semester divide them accordingly and make sure to add atleast 5 courses in each semester. Make it like a simple HTML page format in tabular form for each semester with course name, code, credit hours and type of course (core or elective).I only want the roadmap of courses and nothing else. Do not include any other information.It should be just HTML code like this:
                    <h3>Semester 1</h3>
                    <table>
                        <tr>
                        <th>Course Name</th>
                        <th>Code</th>
                        <th>Credit Hours</th>
                        </tr>
                        <tr>
                        <td>{{Course}}</td>
                        <td>{{code}}</td>
                        <td>{{credit hour}}</td>
                        </tr>
                    </table>"""
            
            # Call AI API to generate roadmap
            full_query = f"Based on this document:\n{doc_text}\n{query}"
            response = generate_response(full_query)
            roadmap_html = response if response else "<div class='alert alert-info'><p>No roadmap content generated. Please try again later.</p></div>"
    
    except Exception as e:
        logger.error("Roadmap generation failed: %s", str(e), exc_info=True)
        roadmap_html = f"<div class='alert alert-danger'><p>Error generating roadmap: {str(e)}</p><p>Please try again later or contact support.</p></div>"

    return render(request, 'Roadmap.html', {'roadmap_html': roadmap_html})

def Avatar(request):
    if request.method == 'GET':
        user_input = request.GET.get('input', '').strip().lower()

        # Predefined responses (no DB)
        responses = {
            "who is rauf": "I am fine.",
            "how are you": "I am good, thank you!",
            "what is your name": "I am Talking Avatar!",
            "good morning": "Good morning to you too!",
            "bye": "Goodbye! Have a great day!"
        }

        reply = responses.get(user_input, "I don't know how to respond to that.")
        if( reply == "I don't know how to respond to that."):
                   reply=generate_response(user_input)
        return JsonResponse({'reply': reply})

    return JsonResponse({'error': 'Invalid request'}, status=400)

def notification(request):
    user = request.user

    # Handle mark as read
    mark_as_read_id = request.GET.get('mark_as_read')
    if mark_as_read_id:
        try:
            notif = Notification.objects.get(id=mark_as_read_id)
            if notif.user:  # Personal
                if notif.user == request.user:
                    notif.is_read = True
                    notif.save()
            else:  # General
                notif.read_by.add(request.user)
        except Notification.DoesNotExist:
            pass

        personal_unread = Notification.objects.filter(user=user, is_read=False).count()
        general_unread = Notification.objects.filter(user__isnull=True).exclude(read_by=user).count()
        unread_count = personal_unread + general_unread

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'unread_count': unread_count})

    # Get both general and personal notifications
    general_notifications = Notification.objects.filter(user__isnull=True)
    personal_notifications = Notification.objects.filter(user=user)
    notifications = (general_notifications | personal_notifications).order_by('-created_at')

    personal_unread = personal_notifications.filter(is_read=False).count()
    general_unread = general_notifications.exclude(read_by=user).count()
    unread_count = personal_unread + general_unread

    return render(request, 'notification.html', {
        'notifications': notifications,
        'unread_count': unread_count,
    })

def teachernotification(request):
    teacher = Teacher.objects.filter(user=request.user).first()
    if not teacher:
        messages.error(request, "You are not authorized to view this page.")
        return redirect("home")

    # Handle mark as read
    mark_as_read_id = request.GET.get('mark_as_read')
    if mark_as_read_id:
        try:
            notif = Notification.objects.get(id=mark_as_read_id, user=request.user)
            notif.is_read = True
            notif.save()
        except Notification.DoesNotExist:
            pass

        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'unread_count': unread_count})

    # Only teacher-related consultation notifications
    notifications = Notification.objects.filter(
        user=request.user,
        message__icontains="consultation"
    ).order_by('-created_at')

    unread_count = notifications.filter(is_read=False).count()

    return render(request, 'teachernotification.html', {
        'notifications': notifications,
        'unread_count': unread_count,
    })

def map(request):
    return render(request,'map.html')

def Events(request):
    try:
        events = Event.objects.all().order_by('-event_date', '-event_time')
        context = {'events': events}
        return render(request, 'Events.html', context)
    except Exception as e:
        logger.error(f"Error loading events: {e}", exc_info=True)
        context = {'events': []}
        return render(request, 'Events.html', context)

def event_delete(request,event_id):
    event = Event.objects.get(id=event_id)
    event.delete()
    return HttpResponseRedirect('/Events/')


def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if request.method == 'POST':
        event.event_name = request.POST.get('event_name')
        event.event_date = request.POST.get('event_date')
        event.event_time = request.POST.get('event_time')
        event.event_venue = request.POST.get('event_venue')
        if request.FILES.get('event_image'):
            event.event_image = request.FILES.get('event_image')
        event.save()
        return redirect('Events')



@login_required
def chatbot(request):
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if request.method == "POST":
        query = (request.POST.get("query") or "").strip()
        if not query:
            if is_ajax:
                return JsonResponse({"error": "Empty message"}, status=400)
        else:
            try:
                response = generate_response(query)
                ChatBot.objects.create(
                    user=request.user,
                    question=query,
                    answer=response,
                )
                if is_ajax:
                    return JsonResponse({"answer": response})
            except Exception as e:
                logger.exception("Chatbot generate_response failed")
                err = str(e) if str(e) else "Something went wrong. Please try again."
                if is_ajax:
                    return JsonResponse({"error": err}, status=500)
                messages.error(request, err)

    profile, _ = UserProfile.objects.get_or_create(
        user=request.user, defaults={"user_type": "student", "department": ""}
    )
    context = {
        "chat": ChatBot.objects.filter(user=request.user).order_by("created_at"),
        "profile": profile,
    }
    return render(request, "chatbot.html", context)

@login_required
def changepassword(request):
    if request.method == 'POST':
       current_password = request.POST.get('current_password')
       new_password = request.POST.get('new_password')
       confirm_password = request.POST.get('confirm_password')
       user = request.user
       if not user.check_password(current_password):
          messages.error(request,'current password is incorrect')
          return redirect('changepassword')
       if new_password != confirm_password:
          messages.error(request,'new password do not match')
          return redirect('changepassword')
       if current_password == new_password:
          messages.error(request,'new password must different from the current password')
          return redirect('changepassword')
       user.set_password(new_password)
       user.save()
       update_session_auth_hash(request,user)
       messages.success(request,"password change successfully")
       return redirect('home')
    return render(request,'changepassword.html')

@login_required
def teacherchange(request):
    if request.method == 'POST':
       current_password = request.POST.get('current_password')
       new_password = request.POST.get('new_password')
       confirm_password = request.POST.get('confirm_password')
       user = request.user
       if not user.check_password(current_password):
          messages.error(request,'current password is incorrect')
          return redirect('teacherchange')
       if new_password != confirm_password:
          messages.error(request,'new password do not match')
          return redirect('teacherchange')
       if current_password == new_password:
          messages.error(request,'new password must different from the current password')
          return redirect('teacherchange')
       user.set_password(new_password)
       user.save()
       update_session_auth_hash(request,user)
       messages.success(request,"password change successfully")
       return redirect('teacherhome')
    return render(request,'teacherchange.html')

def submit_subjects(request):
    if request.method == "POST":
        selected_subjects = request.POST.getlist('subjects')  # list of checked subjects
        
        # Optional: clear previous entries for the user
        AuditSubject.objects.filter(user=request.user).delete()

        # Save new selections with approved=False
        for subject in selected_subjects:
            AuditSubject.objects.create(user=request.user, subject_name=subject, approved=False)
        
        # Redirect back to Audit page or any other page
        return redirect('Audit1')

    # If GET or other, just redirect back
    return redirect('Audit1')

def Audit(request):
    return render(request,'Audit.html')

def Audit1(request):
    return render(request,'Audit1.html')

@login_required
def Appoint(request):
    try:
        query = request.GET.get('search', '')
        if query:
            faculty = Teacher.objects.filter(
                Q(name__icontains=query) | Q(title__icontains=query)
            ).order_by('name')
        else:
            faculty = Teacher.objects.all().order_by('name')
        
        logger.info(f"Found {faculty.count()} teachers for appointment booking")
        context = {'faculty': faculty, 'search_query': query}
        return render(request, 'Appoint.html', context)
    except Exception as e:
        logger.error(f"Error in Appoint view: {e}", exc_info=True)
        messages.error(request, "An error occurred loading the appointment page.", extra_tags='danger')
        return render(request, 'Appoint.html', {'faculty': [], 'search_query': ''})
@login_required
def consult(request, slug):
    teacher = get_object_or_404(Teacher, slug=slug)
    timeslots = teacher.timeslots.all()
    distinct_days = timeslots.values_list('day', flat=True).distinct()

    if request.method == "POST":
        student = request.user
        consult_day = request.POST.get("consultDay")
        consult_time = request.POST.get("consulttime")

        # Save the consultation
        consultation = Consultation.objects.create(
            student=student,
            teacher=teacher,
            day=consult_day,
            time=consult_time
        )
        consultation.save()

       
        Notification.objects.create(
            user=teacher.user,  # assuming Teacher model has OneToOne with auth.User
            message=f"{student.username} has Booked a Consultation On {consult_day} At {consult_time}."
        )

        messages.success(request, "Your Consultation Has Been Booked Successfully!")
        return redirect("meeting")

    return render(request, "consult.html", {
        "teacher": teacher,
        "timeslots": timeslots,
        "distinct_days": distinct_days,
    })


@login_required
def meeting(request):
    consultations = Consultation.objects.filter(student=request.user)

    return render(request, 'meeting.html', {
        "consultations": consultations,
    })

from .models import AuditSubject, Notification, StudentSchedule  # if not already imported

@login_required
def teacherhome(request):
    teacher = Teacher.objects.filter(user=request.user).first()

    if not teacher:
        messages.error(request, "You do not have permission to access this page.")
        return redirect("home")

    if request.method == "POST":
        consultation_id = request.POST.get("consultation_id")
        new_status = request.POST.get("status")
        try:
            consultation = Consultation.objects.get(id=consultation_id, teacher=teacher)
            old_status = consultation.status  # Store the old status before updating
            consultation.status = new_status
            consultation.save()
            messages.success(request, f"Consultation status updated to {new_status}.")

            # Create notification for the student if status is "Accepted" or "Rejected"
            if new_status in ["Accepted", "Rejected"]:
                Notification.objects.create(
                    user=consultation.student,  # Notify the student
                    message=f"Your consultation with {teacher.name} on {consultation.day} at {consultation.time} has been {new_status.lower()}."
                )

        except Consultation.DoesNotExist:
            messages.error(request, "Consultation request not found.")
        return redirect("teacherhome")

    consultations = Consultation.objects.filter(teacher=teacher)
    history_consultations = Consultation.objects.filter(teacher=teacher).exclude(status="Pending").order_by('-created_at')

    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')
    unread_count = notifications.count()

    return render(request, 'teacherhome.html', {
        "consultations": consultations,
        "history_consultations": history_consultations,
        "notifications": notifications,
        "unread_count": unread_count,
    })

@login_required
def history(request):
    # Retrieve the teacher object associated with the logged-in user
    teacher = Teacher.objects.filter(user=request.user).first()
     
    # Check if the user is a teacher
    if not teacher:
        messages.error(request, "You do not have permission to access this page.")
        return redirect("home")  # Redirect to the homepage if the user is not a teacher

    # Handle form submission for status update
    if request.method == "POST":
        consultation_id = request.POST.get("consultation_id")
        new_status = request.POST.get("status")
        try:
            # Retrieve the specific consultation object
            consultation = Consultation.objects.get(id=consultation_id, teacher=teacher)
            # Update the status of the consultation
            consultation.status = new_status
            consultation.save()
            messages.success(request, f"Consultation status updated to {new_status}.")
        except Consultation.DoesNotExist:
            messages.error(request, "Consultation request not found.")

        return redirect("teacherhome")  # Redirect to refresh the page and display updated data

    # Fetch all consultations assigned to the logged-in teacher
    consultations = Consultation.objects.filter(teacher=teacher)
    history_consultations = Consultation.objects.filter(teacher=teacher).exclude(status="Pending").order_by('-created_at')
    # Render the template with the consultations data
    return render(request, 'history.html', {
        "consultations": consultations,
        "history_consultations": history_consultations,
    })

def AboutApp(request):
    return render(request,'AboutApp.html')
    
def policy(request):
    return render(request,'policy.html')

@login_required
def update_profile(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        department = request.POST.get('department')
        profile_image = request.FILES.get('profile_image')

        user = request.user
        user.username = username
        
        # Validate and update email if provided
        if email:
            from .forms import validate_email_domain
            from django import forms
            try:
                validate_email_domain(email)
                # Check if email is already used by another user
                if User.objects.filter(email=email).exclude(id=user.id).exists():
                    messages.error(request, 'This email address is already in use by another user.')
                    return redirect('home')
                user.email = email
            except forms.ValidationError as e:
                messages.error(request, str(e))
                return redirect('home')
        
        user.save()

        profile = user.userprofile
        profile.department = department
        if profile_image:
            profile.profile_image = profile_image
        profile.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('home')  # Replace 'profile' with your profile page URL name
    return redirect('home')

def add_subject(request):
    if request.method == 'POST' and request.user.is_authenticated:
        try:
            # Get semester
            semester_id = request.POST.get('semester')
            new_semester_number = request.POST.get('new_semester_number')

            if semester_id == 'new' and new_semester_number:
                # Create new semester
                try:
                    semester = Semester.objects.create(number=int(new_semester_number))
                except ValueError:
                    messages.error(request, "Invalid semester number.")
                    return redirect('home')
                except Exception:
                    messages.error(request, "Semester already exists.")
                    return redirect('home')
            else:
                try:
                    semester = Semester.objects.get(id=semester_id)
                except Semester.DoesNotExist:
                    messages.error(request, "Selected semester does not exist.")
                    return redirect('home')

            name = request.POST.get('name')
            code = request.POST.get('code')
            teacher_name = request.POST.get('teacher_name')
            room_number = request.POST.get('room_number')
            time_slot = request.POST.get('time_slot')

            # Validate inputs
            if not (name and code and time_slot):
                messages.error(request, "Please fill in all required fields.")
                return redirect('home')

            # Create or get subject
            subject, created = Subject.objects.get_or_create(
                semester=semester,
                code=code,
                defaults={
                    'name': name,
                    'time_slot': time_slot,
                    'teacher_name': teacher_name,
                    'room_number': room_number
                }
            )

            if not created:
                messages.error(request, "A subject with this course code already exists.")
                return redirect('home')

            # Add to student's schedule
            schedule, _ = StudentSchedule.objects.get_or_create(
                student=request.user,
                semester=semester
            )
            schedule.subjects.add(subject)

            messages.success(request, "Subject added successfully!")
            return redirect(f'/home/?semester_id={semester.id}')

        except Exception as e:
            messages.error(request, f"Error adding subject: {str(e)}")
            return redirect('home')

    return redirect('home')
