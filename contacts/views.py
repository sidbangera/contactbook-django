from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages 
from .models import Contact
from .forms import ContactForm 

from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout

import csv
from django.http import HttpResponse

@login_required(login_url='login')
def contact_list(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            new_contact = form.save(commit=False)
            new_contact.owner = request.user
            new_contact.save()
            messages.success(request, 'Contact added successfully!')
            return redirect('contact_list') # Refresh the page instantly
    
    # 2. Handle the normal page load (Showing the list and an empty modal)
    else:
        form = ContactForm()

    user_contacts = Contact.objects.filter(owner=request.user)

    search_query = request.GET.get('q')
    if search_query:
        user_contacts = user_contacts.filter(name__icontains=search_query)

    return render(request, 'contacts/list.html', {'contacts': user_contacts, 'form': form})

# --- AUTHENTICATION VIEWS ---

def register_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Automatically log them in after registering
            messages.success(request, f"Welcome to ContactBook, {user.username}!")
            return redirect('contact_list')
    else:
        form = UserCreationForm()
    return render(request, 'contacts/register.html', {'form': form})

def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('contact_list')
    else:
        form = AuthenticationForm()
    return render(request, 'contacts/login.html', {'form': form})

def logout_user(request):
    logout(request)
    return redirect('login') # Send them back to the login page

# ==========================================
# EDIT & DELETE VIEWS
# ==========================================

@login_required(login_url='login')
def edit_contact(request, pk):
    # Grab the specific contact, BUT ensure it belongs to the logged-in user
    contact = get_object_or_404(Contact, pk=pk, owner=request.user)
    
    if request.method == 'POST':
        # instance=contact tells Django "Update this existing row, don't create a new one"
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contact updated successfully!')
            return redirect('contact_list')
    else:
        # Pre-fill the form with the existing contact data
        form = ContactForm(instance=contact)
        
    return render(request, 'contacts/edit.html', {'form': form, 'contact': contact})

@login_required(login_url='login')
def delete_contact(request, pk):
    # Grab the specific contact, ensuring ownership
    contact = get_object_or_404(Contact, pk=pk, owner=request.user)
    
    if request.method == 'POST':
        contact.delete()
        messages.success(request, 'Contact deleted!')
        return redirect('contact_list')
        
    return render(request, 'contacts/delete.html', {'contact': contact})


# ==========================================
# EXPORT VIEW
# ==========================================

@login_required(login_url='login')
def export_contacts_csv(request):
    # 1. Tell the browser "Get ready to download a CSV file, not a webpage!"
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="my_contacts.csv"'

    # 2. Create the CSV writer
    writer = csv.writer(response)   
    # 3. Write the Header Row (The column names)
    writer.writerow(['Name', 'Phone', 'Email'])
    # 4. Grab ONLY this specific user's contacts from the database
    user_contacts = Contact.objects.filter(owner=request.user)
    # 5. Loop through them and write each one as a new row in the file
    for contact in user_contacts:
        writer.writerow([contact.name, contact.phone, contact.email])

    return response

# ==========================================
# BULK ACTIONS
# ==========================================

@login_required(login_url='login')
def bulk_delete_contacts(request):
    if request.method == 'POST':
        # getlist() grabs every checked box that shares the name 'contact_ids'
        selected_ids = request.POST.getlist('contact_ids')
        
        if selected_ids:
            # SECURITY: We use 'in' to check a list, and enforce the owner rule!
            Contact.objects.filter(id__in=selected_ids, owner=request.user).delete()
            messages.success(request, f'Successfully deleted {len(selected_ids)} contacts.')
        else:
            messages.warning(request, 'No contacts were selected.')
            
    return redirect('contact_list')