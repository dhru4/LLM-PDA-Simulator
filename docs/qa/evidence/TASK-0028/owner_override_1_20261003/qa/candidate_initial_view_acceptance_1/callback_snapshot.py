"""Read-only public named subscription inventory; never retains native holders."""
def snapshot(streams, subscription_class, utc):
    rows=[]
    for label,stream,expected_name in streams:
        items=None;item=None
        try:
            items=stream.get_subscriptions_to_pop()
            if not isinstance(items,tuple) or len(items)>4096:
                raise RuntimeError('Public subscription tuple unavailable or exceeds bounded inventory')
            matches=[]
            for item in items:
                if not isinstance(item,subscription_class):
                    raise RuntimeError('Public inventory item is not documented ISubscription')
                name=item.name
                if not isinstance(name,str):raise RuntimeError('Public subscription name is not str')
                if name==expected_name:
                    enabled=item.enabled
                    if type(enabled) is not bool:raise RuntimeError('Public enabled state is not bool')
                    matches.append({'name':name,'enabled':enabled})
            rows.append({'stream':label,'expected_name':expected_name,'named_count':len(matches),
                         'matches':matches,'status':'CAPTURED','utc':utc()})
        except Exception as exc:
            rows.append({'stream':label,'expected_name':expected_name,'status':'NOT_CAPTURED',
                         'error':{'type':type(exc).__name__,'message':str(exc)},'utc':utc()})
        finally:
            # Holding an ISubscription reference through disable would itself
            # alter lifetime. Only detached primitive records leave this function.
            item=None;items=None
    return {'rows':rows,'captured':all(r['status']=='CAPTURED' for r in rows),
            'named_total':sum(r.get('named_count',0) for r in rows) if all(r['status']=='CAPTURED' for r in rows) else None,
            'holder_references_retained':False}
