from django.urls import path
from . import views
from . import cms_views


from django.conf import settings
from django.conf.urls.static import static

from django.views.generic import RedirectView


urlpatterns = [
    path("robots.txt", views.robots_txt),
    path('favicon.ico', RedirectView.as_view(url='/static/estate/images/logos/favicon.png', permanent=True)),
    path('', views.home, name='home'),
    path('home/', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('buildingprojects/', RedirectView.as_view(pattern_name='buildings_for_sale', permanent=True), name='buildingprojects'),
    path('buildings-for-sale/', cms_views.buildings_for_sale, name='buildings_for_sale'),
    path('buildings-for-sale/<slug:slug>/', cms_views.building_detail, name='building_detail'),
    path('estates/', cms_views.estates_public, name='estates'),
    path('estates/<slug:slug>/', cms_views.estate_detail, name='estate_detail'),
    path('page/<slug:slug>/', cms_views.site_page, name='site_page'),
    path('vigor-partnership/', cms_views.site_page, {'slug': 'vigor-partnership'}, name='vigor_partnership'),
    path('vigor-partnership/apply/', cms_views.vigor_inquiry_submit, name='vigor_inquiry_submit'),
    # Dashboard: editable estates and pages
    path('user/estates-manage/', cms_views.estates_manage, name='estates_manage'),
    path('user/estates-manage/new/', cms_views.estate_create, name='estate_create'),
    path('user/estates-manage/<int:estate_id>/', cms_views.estate_edit, name='estate_edit'),
    path('user/estates-manage/<int:estate_id>/delete/', cms_views.estate_delete, name='estate_delete'),
    path('user/estates-manage/<int:estate_id>/toggle/', cms_views.estate_toggle, name='estate_toggle'),
    path('user/estates-manage/media/<int:media_id>/delete/', cms_views.estate_media_delete, name='estate_media_delete'),
    path('user/buildings-manage/', cms_views.buildings_manage, name='buildings_manage'),
    path('user/buildings-manage/new/', cms_views.building_create, name='building_create'),
    path('user/pages/<slug:slug>/', cms_views.page_edit, name='page_edit'),
    path('user/vigor-inquiries/', cms_views.vigor_inquiries, name='vigor_inquiries'),
    path('user/vigor-inquiries/count/', cms_views.vigor_notification_count, name='vigor_notification_count'),
    path('user/vigor-inquiries/<int:inquiry_id>/', cms_views.vigor_application, name='vigor_application'),
    path('user/vigor-inquiries/<int:inquiry_id>/review/', cms_views.vigor_inquiry_review, name='vigor_inquiry_review'),
    path('user/vigor-inquiries/<int:inquiry_id>/delete/', cms_views.vigor_inquiry_delete, name='vigor_inquiry_delete'),
    path('user/testimonials/', cms_views.testimonials_manage, name='testimonials_manage'),
    path('user/testimonials/save/', cms_views.testimonial_save, name='testimonial_create'),
    path('user/testimonials/<int:testimonial_id>/save/', cms_views.testimonial_save, name='testimonial_edit'),
    path('user/testimonials/<int:testimonial_id>/delete/', cms_views.testimonial_delete, name='testimonial_delete'),
    path('user/site-contact/', cms_views.site_contact_manage, name='site_contact_manage'),
    path('user/offices/save/', cms_views.office_save, name='office_create'),
    path('user/offices/<int:office_id>/save/', cms_views.office_save, name='office_edit'),
    path('user/offices/<int:office_id>/delete/', cms_views.office_delete, name='office_delete'),
    path('user/editor-upload/', cms_views.editor_upload, name='editor_upload'),
    path('user/hero-images/', cms_views.hero_images, name='hero_images'),
    path('user/hero-images/<str:key>/', cms_views.hero_image_save, name='hero_image_save'),
    path('downloadables/', views.downloadables, name='downloadables'),
    path('contact/', views.contact, name='contact'),
    path('realtors-check/', views.realtors_check, name='realtors_check'),
    path('gallery/', views.gallery_view, name='gallery'),
    path('ishiagu/', views.ishiagu, name='ishiagu'),
    
    path('download-form/<int:form_id>/', views.download_form, name='download_form'),

    
    
    # ======================ADMIN URLS=================================
    # Fix the /user redirect issue permanently
    path('user', RedirectView.as_view(url='/user/', permanent=True)),
    
    path('user/', views.userhome, name='user'),
    path('user/signin/', views.signin, name='signin'),

    path('user/signout/', views.signout, name='signout'),
    path('user/profile/', views.profile, name='profile'),
    path('user/create_realtor/', views.create_realtor, name='create_realtor'),
    path('user/realtor_detail/<int:id>', views.realtor_detail, name='realtor_detail'),
    path('user/edit_realtor/<int:id>', views.edit_realtor, name='edit_realtor'),
    path('user/realtors_page', views.realtors_page, name='realtors_page'),
    path('user/delete-realtor/<int:id>/', views.delete_realtor, name='delete_realtor'),
    
    
    # Password reset URLs
    path('password-reset/', views.password_reset_request, name='password_reset'),
    path('password-reset/done/', views.password_reset_done, name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('password-reset-complete/', views.password_reset_complete, name='password_reset_complete'),
     
    
    
    path('user/pay-all-commissions/<int:realtor_id>/', views.pay_all_commissions, name='pay_all_commissions'),
    path('pay-commission/<int:commission_id>/', views.pay_commission, name='pay_commission'),
    
    
    # Property URLs
    path('user/properties/', views.property_list, name='property_list'),
    path('user/properties/register/', views.register_property, name='register_property'),
    path('user/properties/<int:property_id>/', views.property_detail, name='property_detail'),
    path('user/property/edit/<int:property_id>/', views.edit_property, name='edit_property'),
    path('user/property/<int:property_id>/delete/', views.delete_property, name='delete_property'),
    
    # commission URLs
    path('user/commissions/', views.commissions_list, name='commissions_list'),
    
    path('commissions/unpaid/print/', views.unpaid_commissions_print, name='unpaid_commissions_print'),
    path('realtor/<int:realtor_id>/unpaid-commissions-print/', views.realtor_unpaid_commissions_print, name='realtor_unpaid_commissions_print'),
    # Your other URLs...


    
    # ... rest of your URL patterns ...


    
    # Property Sales URLs
    path('user/property-sales/', views.property_sales_list, name='property_sales_list'),
    path('user/property-sales/register/', views.register_property_sale, name='register_property_sale'),
    path('user/property-sales/<int:id>/', views.property_sale_detail, name='property_sale_detail'),
    path('user/property-sale/<int:sale_id>/invoice/', views.property_sale_invoice, name='property_sale_invoice'),
#     property sale email
    path('send-client-email/<int:sale_id>/', views.send_client_email, name='send_client_email'),
    
    path('property-sale/<int:sale_id>/send-email/', views.send_private_email, name='send_private_email'),
    
    path('bulk-email/', views.bulk_email, name='bulk_email'),
    path('send-bulk-email/', views.send_bulk_email, name='send_bulk_email'),
    path('bulk-email-realtors/', views.bulk_email_realtors, name='bulk_email_realtors'),
    path('send-bulk-email-realtors/', views.send_bulk_email_realtors, name='send_bulk_email_realtors'),

    
    
    # Frontend Extras URLs
    path('user/frontend-extras/', views.frontend_extras, name='frontend_extras'),
    path('user/frontend-extras/forms/upload/', views.upload_form, name='upload_form'),
    path('user/frontend-extras/forms/', views.forms_list, name='forms_list'),
    path('user/frontend-extras/forms/<int:form_id>/edit/', views.edit_form, name='edit_form'),
    path('user/frontend-extras/forms/<int:form_id>/delete/', views.delete_form, name='delete_form'),
    
    # general settings: 
    path('user/settings/general/', views.general_settings, name='general_settings'),
    
    
    
    path('estate-images/', views.estate_images_list, name='estate_images_list'),
    # path('estate-images/add/', views.add_estate_image, name='add_estate_image'),
    # path('estate-images/edit/', views.edit_estate_image, name='edit_estate_image'),
    # path('estate-images/delete/', views.delete_estate_image, name='delete_estate_image'),
    
    
     # Status management URLs
    path('realtor/<int:realtor_id>/toggle-status/', 
         views.toggle_realtor_status, 
         name='toggle_realtor_status'),
    
    path('realtor/bulk-update-status/', 
         views.bulk_update_realtor_status, 
         name='bulk_update_realtor_status'),
    
    # API endpoint for AJAX operations (optional)
    path('api/realtor/<int:realtor_id>/status/', 
         views.realtor_status_api, 
         name='realtor_status_api'),
    
    
    # Gallery Management URLs
    path('gallery-management/', views.gallery_management, name='gallery_management'),
    path('add-gallery-image/', views.add_gallery_image, name='add_gallery_image'),
    path('edit-gallery-image/', views.edit_gallery_image, name='edit_gallery_image'),
    path('delete-gallery-image/', views.delete_gallery_image, name='delete_gallery_image'),
    
    
     #     refferal
    path('realtor/register/', views.realtor_register, name='realtor_register'),
    path('realtor/register/<str:referral_code>/', views.realtor_register, name='realtor_register_with_referral'),
    

     # toggle developement status 
    path('user/property-sale/<int:sale_id>/mark-developed/', views.mark_property_developed, name='mark_property_developed'),
     
     
     # Secretary Admin URLs
    path('secretary-admins/', views.secretary_list, name='secretary_list'),
    path('secretary-admins/create/', views.create_secretary, name='create_secretary'),
    path('secretary-admins/edit/<int:secretary_id>/', views.edit_secretary, name='edit_secretary'),
    path('secretary-admins/delete/<int:secretary_id>/', views.delete_secretary, name='delete_secretary'),
    path('secretary-admins/toggle-status/<int:secretary_id>/', views.toggle_secretary_status, name='toggle_secretary_status'),
    path('secretary-admins/reset-password/<int:secretary_id>/', views.reset_secretary_password, name='reset_secretary_password'),
    path('secretary-dashboard/', views.secretary_dashboard, name='secretary_dashboard'),


    
    
]
from django.urls import re_path
from django.views.static import serve

# Serve media files (images, uploads) - using re_path since static() only works with DEBUG=True
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
