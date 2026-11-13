import type {Route} from './+types/api.newsletter';

/**
 * Newsletter sign-up. Creates a marketing-consenting customer through the
 * Storefront API, so the address shows up in Shopify under Customers and can be
 * emailed from Shopify Email. The password is random and never shown: the
 * person did not ask for an account, only for the list.
 */
export async function action({request, context}: Route.ActionArgs) {
  const form = await request.formData();
  const email = String(form.get('email') ?? '').trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
    return Response.json({error: 'Please enter a valid email address.'}, {status: 400});
  }
  // Shopify caps passwords at 40 characters.
  const password = crypto.randomUUID().replace(/-/g, '').slice(0, 32) + 'Aa1!';
  const {customerCreate} = await context.storefront.mutate(CREATE, {
    variables: {input: {email, password, acceptsMarketing: true}},
  });
  const errs = customerCreate?.customerUserErrors ?? [];
  // "Taken" means they are already a customer: from their side that is success.
  const fatal = errs.filter((e) => e.code !== 'TAKEN');
  if (fatal.length) {
    console.error('newsletter', JSON.stringify(fatal));
    return Response.json(
      {error: 'We could not add you just now. Please message us on WhatsApp instead.'},
      {status: 502},
    );
  }
  return Response.json({ok: true});
}

const CREATE = `#graphql
  mutation Subscribe($input: CustomerCreateInput!) {
    customerCreate(input: $input) {
      customer { id }
      customerUserErrors { code field message }
    }
  }
` as const;
