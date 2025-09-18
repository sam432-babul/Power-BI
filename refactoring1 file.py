1.address.py

class Address:
    HOME_ADDRESS_TYPE = 'HOME'
    WORK_ADDRESS_TYPE = 'WORK'

    def __init__(self, address_type, address1, address2, zip_code, country):
        self.address_type = address_type
        self.address1 = address1
        self.address2 = address2
        self.zip_code = zip_code
        self.country = country


class AddressFormatter:
    @staticmethod
    def format_address(address):
        return f'{address.address_type} {address.address1} {address.address2} {address.zip_code} {address.country}'
		
2. contact.py

class Contact:
    EMAIL_CONTACT_TYPE = 'EMAIL'
    SKYPE_CONTACT_TYPE = 'SKYPE'
    FACEBOOK_CONTACT_TYPE = 'FACEBOOK'
    LINKEDIN_CONTACT_TYPE = 'LINKEDIN'

    def __init__(self, contact_type, contact):
        self.contact_type = contact_type
        self.contact = contact


class ContactFormatter:
    @staticmethod
    def format_contact(contact):
        return f'{contact.contact_type} {contact.contact}'



3. person.py

from address import Address
from contact import Contact
from phone import Phone


class Person:
    
    def __init__(self, first_name, last_name, birthday, addresses, phones, contacts):
        self.first_name = first_name
        self.last_name = last_name
        self.birthday = birthday
        self.addresses = [
            Address(
                address.type,
                address.address1,
                address.address2,
                address.zip,
                address.country,
            )
            for address in addresses
        ]
        self.phones = [
            Phone(
                phone.type,
                phone.number,
            )
            for phone in phones
        ]
        self.contacts = [
            Contact(
                contact.type,
                contact.contact,
            )
            for contact in contacts
        ]


4. person_controller.py

from person import Person

from dotenv import load_dotenv
from fastapi import FastAPI, status
from fastapi_utils.cbv import cbv
from fastapi_utils.inferring_router import InferringRouter

from person_service import PersonService

load_dotenv(dotenv_path='../')
app = FastAPI()

templates = Jinja2Templates(directory='templates')
router = InferringRouter()


@cbv(router)
class PersonController:

    def __init__(self, person_service: PersonService):
        self.person_service = person_service

    @router.get("/contact")
    def find_by_email(self, request, response):
        email = request.query['email']

        if self.person_service.validation_service.is_valid_email(email):
            response.status_code = status.HTTP_200_OK
            return self.person_service.find_person_by_email(email)

        response.status_code = status.HTTP_400_BAD_REQUEST
        return {
            'message': 'Email is required',
            'details': 'email field is empty or invalid',
        }

    @router.post("/contact")
    def store_person(self, request, response):
        person = Person(
            request.body.firstName,
            request.body.lastName,
            request.body.birthday,
            request.body.addresses,
            request.body.phones,
            request.body.contacts,
        )

        if self.person_service.validation_service.validate_email(person):
            self.person_service.store(person)
            response.status_code = status.HTTP_200_OK

        response.status_code = status.HTTP_400_BAD_REQUEST
        return {
            'message': 'Email is required',
            'details': 'contact has no any valid emails',
        }



5. person_email_service.py

import os
import smtplib

from fastapi.templating import Jinja2Templates
from contact import Contact

templates = Jinja2Templates(directory='templates')


class EmailService:

    owner_name = os.getenv('OWNER_NAME')
    owner_email = os.getenv('OWNER_EMAIL')

    def greet_person(self, person):
        recipients = [contact for contact in person.contacts if contact.type == Contact.EMAIL_CONTACT_TYPE]

        body = self._prepare_email_body(person)
        self._send_email(
            recipients,
            body,
        )

    def _send_email(self, recipients, body):
        smtp = smtplib.SMTP(
            os.getenv('MAIL_HOST'),
            os.getenv('MAIL_PORT'),
        )
        smtp.starttls()

        smtp.login(
            os.getenv('MAIL_USERNAME'),
            os.getenv('MAIL_PASSWORD'),
        )
        smtp.sendmail(self.owner_email, recipients, body)
        smtp.quit()

    def _prepare_email_body(self, person):
        return templates.TemplateResponse('greeting.html', {'person': person})


6. person_service.py

from contact import Contact
from person_email_service import EmailService
from person_validation_service import ValidationService


class PersonService:

    persons = []

    def __init__(self):
        self.email_service = EmailService()
        self.validation_service = ValidationService()

    def store(self, person):
        self.persons.append(person)
        self.email_service.greet_person(person)

    def find_person_by_email(self, email):
        for person in self.persons:
            for contact in person.contacts:
                if contact.type == Contact.EMAIL_CONTACT_TYPE and contact.contact == email:
                    return contact


7. person_validation_service.py

import re

from contact import Contact


class ValidationService:

    EMAIL_PATTERN = r'^(([^<>()\\[\\]\\\\.,;:\\s@"]+(\\.[^<>()\\[\\]\\\\.,;:\\s@"]+)*)|(".+"))@((\\[[0-9]{1,3}' \
                    r'\\.[0-9]{1,3}\\.[0-9]{1,3}\\.[0-9]{1,3}])|(([a-zA-Z\\-0-9]+\\.)+[a-zA-Z]{2,}))$'

    def is_valid_email(self, email):
        return email and re.match(self.EMAIL_PATTERN, email)

    def validate_emails(self, person):
        for contact in person.contacts:
            if contact.type == Contact.EMAIL_CONTACT_TYPE and self.is_valid_email(contact.contact):
                return contact

    def validate_person(self, person):
        for contact in person.contacts:
            self.validate_contact(contact)

    def validate_contact(self, contact):
        if contact.type == Contact.EMAIL_CONTACT_TYPE:
            self.validate_email(contact.contact)

    def validate_email(self, email):
        if not self.is_valid_email(email):
            raise ValueError('Email field is empty or invalid')


8. phone.py

class Phone:

    PRIMARY_PHONE_TYPE = 'PRIMARY'
    HOME_PHONE_TYPE = 'HOME'
    WORK_PHONE_TYPE = 'WORK'
    MOBILE_PHONE_TYPE = 'MOBILE'

    def __init__(self, type_, number):
        self.type_ = type_
        self.number = number

    def __str__(self):
        return f'{self.type_} {self.number}'


