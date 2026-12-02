#!/usr/bin/python

import unicodedata

from crispy_forms.helper import FormHelper
from django import forms

from apis_core.apis_labels.models import Label
from apis_core.apis_vocabularies.models import LabelType
from apis_core.helper_functions import DateParser


def get_alphabetical_sort_key(obj):
    """Sorts case-insensitively and treats umlauts like their base letter."""
    decomposed = unicodedata.normalize("NFKD", str(obj))
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


LABEL_TYPE_PREFIXES = {
    "person": "Person_",
    "work": "Werk_",
    "place": "Ort_",
    "institution": "Institution_",
    "event": "Ereignis_",
}


def get_label_types_for_entity(entity_type):
    """Label types allowed for an entity type: only those whose name starts
    with the entity's prefix (e.g. "Person_"), so there may be none at all.
    Without a known entity type all label types are returned."""
    if isinstance(entity_type, type):
        entity_type = entity_type.__name__
    prefix = LABEL_TYPE_PREFIXES.get(str(entity_type or "").lower())
    label_types = LabelType.objects.all()
    if prefix:
        label_types = label_types.filter(name__istartswith=prefix)
    return label_types


##############################################
# Generic
##############################################


class EntityLabelForm(forms.ModelForm):
    class Meta:
        model = Label
        fields = [
            "label",
            "isocode_639_3",
            "label_type",
            "start_date_written",
            "end_date_written",
        ]

    def save(self, site_instance, instance=None, commit=True):
        cd = self.cleaned_data
        if instance:
            x = Label.objects.get(pk=instance)
            x.label = cd["label"]
            x.isocode_639_3 = cd["isocode_639_3"]
            x.label_type = cd["label_type"]
            x.start_date_written = cd["start_date_written"]
            x.end_date_written = cd["end_date_written"]
        else:
            x = super().save(commit=False)
            x.temp_entity = site_instance
        x.save()
        return x

    def __init__(self, siteID=None, *args, **kwargs):
        entity_type = kwargs.pop("entity_type", False)
        self.request = kwargs.pop("request", False)
        super().__init__(*args, **kwargs)
        self.fields["label"].required = True
        self.fields["label_type"].required = True
        # the queryset restricts validation, the choices add the sorting
        label_types = get_label_types_for_entity(entity_type)
        self.fields["label_type"].queryset = label_types
        self.fields["label_type"].choices = [("", "---------")] + [
            (x.pk, str(x)) for x in sorted(label_types, key=get_alphabetical_sort_key)
        ]
        self.helper = FormHelper()
        self.helper.form_class = "EntityLabelForm"
        self.helper.form_tag = False

        instance = getattr(self, "instance", None)
        if instance != None:
            if instance.start_date_written:
                self.fields[
                    "start_date_written"
                ].help_text = DateParser.get_date_help_text_from_dates(
                    single_date=instance.start_date,
                    single_start_date=instance.start_start_date,
                    single_end_date=instance.start_end_date,
                    single_date_written=instance.start_date_written,
                )
            else:
                self.fields[
                    "start_date_written"
                ].help_text = DateParser.get_date_help_text_default()

            if instance.end_date_written:
                self.fields[
                    "end_date_written"
                ].help_text = DateParser.get_date_help_text_from_dates(
                    single_date=instance.end_date,
                    single_start_date=instance.end_start_date,
                    single_end_date=instance.end_end_date,
                    single_date_written=instance.end_date_written,
                )
            else:
                self.fields[
                    "end_date_written"
                ].help_text = DateParser.get_date_help_text_default()


##############################################
# Person
##############################################


class PersonLabelForm(EntityLabelForm):
    pass


##############################################
# Institutions
##############################################


class InstitutionLabelForm(EntityLabelForm):
    pass


##############################################
# Places
##############################################


class PlaceLabelForm(EntityLabelForm):
    pass


##############################################
# Events
##############################################


class EventLabelForm(EntityLabelForm):
    pass
