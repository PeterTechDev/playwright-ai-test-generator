# Example user story

> As a shopper, I want to search for a product, add the first result to my cart,
> and see the cart-count badge increment by 1.

## Acceptance criteria

- Search box accepts free text.
- Submitting the search displays at least one product card.
- "Add to cart" on the first card increments the visible cart counter.

## Run

```bash
python -m generator \
  --story "$(cat examples/user_story.md)" \
  --url   "https://practicesoftwaretesting.com" \
  --out   examples/output.spec.ts
```
