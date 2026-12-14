#    Licensed under the Apache License, Version 2.0 (the "License"); you may
#    not use this file except in compliance with the License. You may obtain
#    a copy of the License at
#
#         http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#    WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#    License for the specific language governing permissions and limitations
#    under the License.


from toscaparser.common.exception import ExceptionCollector, ValidationError
from toscaparser.elements.statefulentitytype import StatefulEntityType, _is_simple_type


class DataType(StatefulEntityType):
    '''TOSCA built-in and user defined complex data type.'''

    def __init__(self, datatypename, custom_def=None):
        self._simple = None
        super(DataType, self).__init__(datatypename,
                                       self.DATATYPE_NETWORK_PREFIX,
                                       custom_def)
        if self.value_type and self.entity_value(self.defs, 'properties'):
            ExceptionCollector.appendException(
                ValidationError(message=f'Invalid datatype "{datatypename}": can not define both "type" and "properties" fields.')
            )

    @property
    def parent_type(self):
        '''Return a datatype this datatype is derived from.'''
        ptype = self.derived_from(self.defs)
        if ptype and not _is_simple_type(ptype):
            return DataType(ptype, self.custom_def)
        return None

    @property
    def value_type(self):
        '''Return the built-in type of a simple datatype's value, or None for a complex datatype.'''
        return self._simple_types()[1]

    def simple_types(self):
        '''Return a simple datatype and the datatypes its value type comes from, nearest first.'''
        return self._simple_types()[0]

    def _simple_types(self):
        if self._simple is None:
            from toscaparser.elements.constraints import Schema

            self._simple = ([], None)
            types, seen, datatype = [], set(), self
            while datatype is not None and datatype.type not in seen:
                seen.add(datatype.type)
                types.append(datatype)
                # "type" names the value's type; without one it comes from the parent
                name = datatype.entity_value(datatype.defs, 'type') or datatype.derived_from(datatype.defs)
                if name in Schema.PROPERTY_TYPES:
                    self._simple = (types, name)
                    break
                datatype = DataType(name, datatype.custom_def) if name else None
        return self._simple
