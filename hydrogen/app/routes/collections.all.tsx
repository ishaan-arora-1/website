import {redirect} from 'react-router';

// The theme's "all murtis" collection is the real catalogue page.
export function loader() {
  return redirect('/collections/all-murtis', 301);
}
