import { type SchemaTypeDefinition } from 'sanity'
import { postType } from './schemaTypes/post'

export const schema: { types: SchemaTypeDefinition[] } = {
  types: [postType],
}
