"""Coach-readable facts and assumption disclosure, kept out of solver code."""
import pandas as pd
import streamlit as st
from cu_data import DATA,evidence,read_json,historical_lineups

def show_evidence():
    meta=read_json('cu_provenance.json')
    st.caption(f"Official CU snapshot: {meta['games']} games through {meta['through_date']} · {meta['players']} players with recorded statistics. This is a saved snapshot, not a live feed.")
    with st.expander('Player evidence, observed lineups, and assumptions'):
        tabs=st.tabs(['Player evidence','Observed lineups','Sources and assumptions'])
        with tabs[0]:
            records=evidence()
            st.dataframe(pd.DataFrame(records)[['name','position','games','minutes','three_pm','three_pa','adjusted_three_pct','adjusted_assists_per40','adjusted_rebounds_per40','sample']],hide_index=True,width='stretch',column_config={'adjusted_three_pct':'Adjusted 3P% (assumed prior)','adjusted_assists_per40':'Adjusted AST/40','adjusted_rebounds_per40':'Adjusted REB/40'})
            st.caption('Published totals are retained separately. Adjusted metrics blend small samples with this roster’s pooled averages: 20 prior three-point attempts and 100 prior minutes. Prior strengths and 1–10 scaling are modeling assumptions, not validated estimates.')
            st.download_button('Download official player totals',(DATA/'cu_player_stats.csv').read_text(),'cu-player-stats.csv','text/csv')
        with tabs[1]:
            rows=historical_lineups()
            st.write(f"{len(rows)} distinct lineups reconstructed from {meta['verified_games']} games; {meta['excluded_games']} games excluded.")
            st.dataframe([{'Lineup':r['lineup'],'Observed minutes':r['minutes'],'Games':r['games']} for r in rows],hide_index=True,width='stretch',column_config={'Lineup':st.column_config.TextColumn(width='medium'),'Observed minutes':st.column_config.NumberColumn(width='small'),'Games':st.column_config.NumberColumn(width='small')})
            st.caption('Sorted by time together, not performance. Every included game preserves five players and covers 40 minutes. Reconstructed player times agree with rounded official box-score minutes within 61 seconds. Unseen lineups are untested in this sample, not necessarily poor.')
            st.download_button('Download verified rotation stints',(DATA/'cu_verified_stints.json').read_text(),'cu-verified-stints.json','application/json')
        with tabs[2]:
            st.markdown(f"[Official player statistics]({meta['source']}) · [Official roster]({meta['roster_source']})")
            st.write('**Measured:** shooting counts, assists, turnovers, rebounds, minutes, and substitution events. **Derived:** shooting, creation, ball-security, and rebounding preference ratings. **Coach assumptions:** both defense ratings (initially neutral 5), role qualifications, availability, minutes caps, rest rules, and game state.')
            st.write('CU mode starts a hypothetical upcoming segment with everyone available, zero current-game minutes/fouls, fully rested, and 32-minute caps. These are editable demonstration assumptions; they do not report actual player availability or a current game.')
            st.write('By default the candidate pool excludes players with fewer than 60 recorded minutes; this is an editable sample-size policy, not a report of availability. Initial handler flags use guard position, at least 60 season minutes, and adjusted AST/40 ≥3. Interior-role flags use listed F or C positions. Review these role hypotheses for the intended matchup.')
            st.write('Two roster members have no rows in the published statistics and are omitted rather than assigned invented performance: '+', '.join(meta['missing_from_stats'])+'.')
            st.write('The CBBD lineup export was excluded after its aggregate time and scoring did not reconcile with official totals. Historical context uses independently reconstructed official CU substitution logs. No Kaggle action labels or learned player-interaction effects are used.')
            st.dataframe(read_json('cu_game_audit.json'),column_order=['game_id','status','stints','max_minutes_error_seconds','source'],hide_index=True,width='stretch')
